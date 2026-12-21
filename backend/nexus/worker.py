"""Run separately: python -m nexus.worker. A durable action row is the MVP outbox."""
import time
from sqlalchemy import select, update
from .db import Action, Agent, Tool, Grant, Approval, User, Organization, now
from .config import Settings
from .db import database
from .mock_connector import UncertainOutcome
from .business_connector import business_connector, connector_identity
from .service import active_policy, canonical, audit, verify
from .security import digest, PERMISSIONS
from .dispatch_contract import tool_contract_current, approval_reviewer_current
from .execution_completion import completion_state
from .runtime_context import environment_user_allowed
from .durable import run_flow_once
from .ingestion import run_ingestion_once
from .neural_index_jobs import run_index_job_once


def run_once(factory, settings, connector):
    # Recover an expired dispatched lease conservatively; never replay blindly.
    with factory.begin() as db:
        recovered_at = now()
        expired = db.scalars(select(Action).where(Action.status == 'executing', Action.lease_until <= recovered_at)).all()
        for row in expired:
            changed = db.execute(update(Action).where(Action.id == row.id,
                Action.status == 'executing', Action.attempts == row.attempts,
                Action.lease_until == row.lease_until, Action.lease_until <= recovered_at).values(
                    status='outcome_unknown', updated=recovered_at))
            if changed.rowcount == 1:
                db.refresh(row)
                audit(db, row.org_id, 'worker', 'execution.lease_expired', row)
    with factory.begin() as db:
        candidate = db.scalar(select(Action).where(Action.status == 'queued').order_by(Action.created).limit(1))
        if not candidate: return False
        db.execute(update(Organization).where(Organization.id==candidate.org_id).values(name=Organization.name))
        claimed = db.execute(update(Action).where(Action.id == candidate.id, Action.status == 'queued').values(
            status='executing', lease_until=now() + 60, attempts=Action.attempts + 1, updated=now()))
        if claimed.rowcount != 1: return False
        db.refresh(candidate)
        agent = db.scalar(select(Agent).where(Agent.id == candidate.agent_id).with_for_update())
        requester=db.get(User,candidate.requester_id)
        allowed=(agent and agent.org_id==candidate.org_id and agent.env==candidate.env
                 and environment_user_allowed(db,agent.owner_id,candidate.org_id,candidate.env,allow_non_staging=settings.mode=='local')
                 and requester and requester.org_id==candidate.org_id
                 and environment_user_allowed(db,requester.id,candidate.org_id,candidate.env,allow_non_staging=settings.mode=='local'))
        if candidate.principal.startswith('agent:'):
            allowed=allowed and candidate.principal=='agent:'+agent.id and requester.id==agent.owner_id
        else:
            allowed=allowed and 'operate' in PERMISSIONS.get(requester.role,set())
        if not allowed:
            candidate.status='blocked';candidate.reason='DISPATCH_ENVIRONMENT_ACCESS_CHANGED';candidate.updated=now()
            audit(db,candidate.org_id,'worker','execution.blocked',candidate)
            return True
        binding = candidate.envelope.get('proposal_evidence')
        if type(binding) is dict and binding.get('version') == 2:
            from .reference_handoff import reference_mode
            if not reference_mode(settings):
                candidate.status='blocked';candidate.reason='REFERENCE_HANDOFF_DISABLED';candidate.updated=now()
                audit(db,candidate.org_id,'worker','execution.blocked',candidate)
                return True
        from .proposal_evidence import action_current
        if not action_current(db,candidate,requester):
            candidate.status='blocked';candidate.reason='PROPOSAL_EVIDENCE_CHANGED';candidate.updated=now()
            audit(db,candidate.org_id,'worker','execution.blocked',candidate)
            return True
        tool = db.scalar(select(Tool).where(Tool.id == candidate.tool_id,
                         Tool.org_id == candidate.org_id, Tool.env == candidate.env).with_for_update())
        if not tool_contract_current(tool, candidate.envelope, tool_id=candidate.tool_id,
                                     organization=candidate.org_id, environment=candidate.env):
            candidate.status='blocked';candidate.reason='DISPATCH_TOOL_CONTRACT_CHANGED';candidate.updated=now()
            audit(db,candidate.org_id,'worker','execution.blocked',candidate)
            return True
        policy = active_policy(db, candidate.org_id,environment=candidate.env)
        grant = db.scalar(select(Grant).where(Grant.org_id == candidate.org_id, Grant.env == candidate.env,
                     Grant.agent_id == candidate.agent_id, Grant.tool_id == candidate.tool_id,
                     Grant.scope == candidate.envelope['action']))
        approval = db.scalar(select(Approval).where(Approval.action_id == candidate.id,Approval.org_id==candidate.org_id,Approval.env==candidate.env))
        valid = (agent and agent.status == 'active' and agent.generation == candidate.generation and grant and
                 policy.version == candidate.policy_version and candidate.envelope.get('destination')==connector_identity(settings) and digest(canonical(candidate.envelope)) == candidate.payload_hash)
        if candidate.decision == 'require_approval':
            valid = valid and approval and approval.status == 'approved' and approval.expires > now() and approval.payload_hash == candidate.payload_hash
            if valid:
                reviewer = db.scalar(select(User).where(User.id == approval.approver_id,
                                     User.org_id == candidate.org_id).with_for_update())
                if not action_current(db,candidate,reviewer):
                    candidate.status='blocked';candidate.reason='PROPOSAL_EVIDENCE_CHANGED';candidate.updated=now()
                    audit(db,candidate.org_id,'worker','execution.blocked',candidate)
                    return True
                if not approval_reviewer_current(approval, candidate, reviewer,
                        can_approve=bool(reviewer and 'approve' in PERMISSIONS.get(reviewer.role,set())),
                        has_access=bool(reviewer and environment_user_allowed(db,reviewer.id,
                            candidate.org_id,candidate.env,allow_non_staging=settings.mode=='local'))):
                    candidate.status='blocked';candidate.reason='DISPATCH_REVIEWER_ACCESS_CHANGED';candidate.updated=now()
                    audit(db,candidate.org_id,'worker','execution.blocked',candidate)
                    return True
        if not valid:
            candidate.status = 'blocked'; candidate.reason = 'DISPATCH_AUTHORIZATION_CHANGED'
            audit(db, candidate.org_id, 'worker', 'execution.blocked', candidate)
            return True
        action_id, envelope, org = candidate.id, candidate.envelope, candidate.org_id
        attempt, claim_lease, environment = candidate.attempts, candidate.lease_until, candidate.env
        audit(db, org, 'worker', 'execution.started', candidate, {'attempt': candidate.attempts})
        # Commit establishes the documented dispatch cutoff. Later revocation cannot undo this external call.
    try:
        result = connector.invoke(action_id, envelope, envelope.get('simulation', 'normal'))
        status = 'verified' if verify(envelope, result) else 'failed'
    except UncertainOutcome:
        result, status = {}, 'outcome_unknown'
    except ValueError:
        result, status = {}, 'failed'
    except Exception:
        # Unknown connector failures may have side effects. Avoid false failure/automatic replay.
        result, status = {}, 'outcome_unknown'
    with factory.begin() as db:
        action = db.scalar(select(Action).where(Action.id == action_id,
                           Action.org_id == org, Action.env == environment).with_for_update())
        if action is None:
            return True
        completed_at = now()
        state = completion_state(action, attempt=attempt, lease_until=claim_lease, timestamp=completed_at)
        if state == 'superseded':
            audit(db, org, 'worker', 'execution.completion_ignored', action, {'attempt': attempt})
            return True
        values = ({'status': 'outcome_unknown', 'reason': 'EXECUTION_COMPLETION_AFTER_LEASE',
                   'updated': completed_at} if state == 'expired' else {
                       'status': status, 'updated': completed_at, 'external_ref': result.get('external_ref'),
                       'verification': {'matched': status == 'verified', 'result': result}})
        changed = db.execute(update(Action).where(Action.id == action_id,
            Action.org_id == org, Action.env == environment, Action.status == 'executing',
            Action.attempts == attempt, Action.lease_until == claim_lease).values(**values))
        db.refresh(action)
        if changed.rowcount != 1:
            audit(db, org, 'worker', 'execution.completion_ignored', action, {'attempt': attempt})
            return True
        if state == 'expired':
            audit(db, org, 'worker', 'execution.completion_expired', action, {'attempt': attempt})
            return True
        audit(db, org, 'worker', 'execution.' + status, action, {'external_ref': action.external_ref})
    return True


def main():
    settings = Settings.from_env(); settings.validate()
    _, factory = database(settings.database_url); connector = business_connector(settings)
    print('NEXUS execution worker started. Waiting for authorized queued actions; keep this terminal open.', flush=True)
    while True:
        try:
            did_action=run_once(factory, settings, connector)
            did_run=run_flow_once(factory,settings)
            did_intake=run_ingestion_once(factory,settings) if settings.ingestion_in_action_worker else False
            did_index=run_index_job_once(factory,settings)
            if not did_action and not did_run and not did_intake and not did_index: time.sleep(1)
        except KeyboardInterrupt:
            print('NEXUS execution worker stopped.', flush=True)
            break
        except Exception:
            # No sensitive payloads or secrets in operational errors. DB failures leave work persisted.
            print('Worker control unavailable; protected dispatch paused.', flush=True); time.sleep(3)


if __name__ == '__main__': main()
