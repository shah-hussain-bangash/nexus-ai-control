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
from .runtime_context import environment_user_allowed
from .durable import run_flow_once
from .ingestion import run_ingestion_once
from .neural_index_jobs import run_index_job_once


def run_once(factory, settings, connector):
    # Recover an expired dispatched lease conservatively; never replay blindly.
    with factory.begin() as db:
        expired = db.scalars(select(Action).where(Action.status == 'executing', Action.lease_until < now())).all()
        for row in expired:
            changed = db.execute(update(Action).where(
                Action.id == row.id, Action.status == 'executing',
                Action.attempts == row.attempts, Action.lease_until == row.lease_until,
                Action.lease_until < now()).values(status='outcome_unknown', updated=now()))
            if changed.rowcount == 1:
                audit(db, row.org_id, 'worker', 'execution.lease_expired', row)
    with factory.begin() as db:
        candidate = db.scalar(select(Action).where(Action.status == 'queued').order_by(Action.created).limit(1))
        if not candidate: return False
        # Share human-write admission ordering through the dispatch cutoff.
        # In particular, reviewer revocation cannot commit after validation but
        # before this transaction commits the authorized external invocation.
        db.execute(update(Organization).where(Organization.id == candidate.org_id).values(name=Organization.name))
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
        # Corrupted stored JSON must not raise before integrity validation and
        # roll back this claim forever ahead of otherwise eligible queued work.
        if (not isinstance(candidate.envelope, dict) or
                not isinstance(candidate.envelope.get('action'), str) or
                digest(canonical(candidate.envelope)) != candidate.payload_hash):
            candidate.status='blocked';candidate.reason='DISPATCH_AUTHORIZATION_CHANGED';candidate.updated=now()
            audit(db,candidate.org_id,'worker','execution.blocked',candidate)
            return True
        policy = active_policy(db, candidate.org_id,environment=candidate.env)
        grant = db.scalar(select(Grant).where(Grant.org_id == candidate.org_id, Grant.env == candidate.env,
                     Grant.agent_id == candidate.agent_id, Grant.tool_id == candidate.tool_id,
                     Grant.scope == candidate.envelope['action']))
        tool = db.scalar(select(Tool).where(Tool.id == candidate.tool_id, Tool.org_id == candidate.org_id,
                     Tool.env == candidate.env).with_for_update())
        approval = db.scalar(select(Approval).where(Approval.action_id == candidate.id,Approval.org_id==candidate.org_id,Approval.env==candidate.env))
        valid = (agent and agent.status == 'active' and agent.generation == candidate.generation and grant and
                 tool and tool.status == 'validated' and tool.version == candidate.envelope.get('tool_version') and
                 policy.version == candidate.policy_version and candidate.envelope.get('destination')==connector_identity(settings) and digest(canonical(candidate.envelope)) == candidate.payload_hash)
        if candidate.decision == 'require_approval':
            valid = valid and approval and approval.status == 'approved' and approval.expires > now() and approval.payload_hash == candidate.payload_hash
            reviewer = db.get(User, approval.approver_id) if approval and approval.approver_id else None
            valid = valid and reviewer and reviewer.active and reviewer.org_id == candidate.org_id and reviewer.id != candidate.requester_id and 'approve' in PERMISSIONS.get(reviewer.role, set()) and environment_user_allowed(db, reviewer.id, candidate.org_id, candidate.env, allow_non_staging=settings.mode == 'local')
        if not valid:
            candidate.status = 'blocked'; candidate.reason = 'DISPATCH_AUTHORIZATION_CHANGED'
            audit(db, candidate.org_id, 'worker', 'execution.blocked', candidate)
            return True
        action_id, envelope, org = candidate.id, candidate.envelope, candidate.org_id
        attempt, lease_until = candidate.attempts, candidate.lease_until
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
        # Completion belongs to this still-current claim, not merely this action ID.
        # A lease recovery/reconciliation may finish while the connector is returning.
        changed = db.execute(update(Action).where(
            Action.id == action_id, Action.status == 'executing',
            Action.attempts == attempt, Action.lease_until == lease_until,
            Action.lease_until > now()).values(
                status=status, updated=now(), external_ref=result.get('external_ref'),
                verification={'matched': status == 'verified', 'result': result}))
        action = db.get(Action, action_id)
        if changed.rowcount == 1:
            audit(db, org, 'worker', 'execution.' + status, action, {'external_ref': action.external_ref})
        else:
            audit(db, org, 'worker', 'execution.late_result_ignored', action,
                  {'attempt': attempt, 'reason': 'DISPATCH_CLAIM_CHANGED_OR_EXPIRED'})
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
