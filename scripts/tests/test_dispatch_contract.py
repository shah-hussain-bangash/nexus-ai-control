"""Registry changes must invalidate the submitted tool contract before I/O."""
import copy
from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'backend'))
from nexus.dispatch_contract import tool_contract_current, approval_reviewer_current


class DispatchContractTests(unittest.TestCase):
    def setUp(self):
        self.tool = SimpleNamespace(id='tool-1', org_id='workspace-1', env='staging',
                                    kind='purchase', status='validated', version='1.0')
        self.envelope = {'tool_id': 'tool-1', 'org_id': 'workspace-1', 'env': 'staging',
                         'tool_version': '1.0', 'schema_version': '1',
                         'action': 'purchase:create', 'resource': 'purchase_requests'}

    def allowed(self, tool=None, envelope=None):
        return tool_contract_current(self.tool if tool is None else tool,
                                     self.envelope if envelope is None else envelope,
                                     tool_id='tool-1', organization='workspace-1', environment='staging')

    def test_current_purchase_and_supplier_contracts(self):
        self.assertTrue(self.allowed())
        self.tool.kind = 'supplier'
        self.envelope.update(action='supplier:read', resource='suppliers')
        self.assertTrue(self.allowed())

    def test_registry_identity_status_version_kind_changes_block(self):
        for name, value in [('id', 'other'), ('org_id', 'other'), ('env', 'production'),
                            ('status', 'draft'), ('status', 'disabled'), ('version', '2.0'),
                            ('kind', 'supplier'), ('kind', 'unknown')]:
            with self.subTest(field=name, value=value):
                tool = copy.copy(self.tool)
                setattr(tool, name, value)
                self.assertFalse(self.allowed(tool=tool))

    def test_envelope_identity_action_resource_and_versions_must_match(self):
        for name, value in [('tool_id', 'other'), ('org_id', 'other'), ('env', 'production'),
                            ('action', 'supplier:read'), ('resource', 'suppliers'),
                            ('tool_version', '2.0'), ('schema_version', '2')]:
            with self.subTest(field=name):
                envelope = {**self.envelope, name: value}
                self.assertFalse(self.allowed(envelope=envelope))
                envelope.pop(name)
                self.assertFalse(self.allowed(envelope=envelope))

    def test_missing_registry_or_invalid_envelope_blocks(self):
        for envelope in [None, [], 'invalid']:
            self.assertFalse(tool_contract_current(self.tool, envelope, tool_id='tool-1',
                                                   organization='workspace-1', environment='staging'))
        self.assertFalse(tool_contract_current(None, self.envelope, tool_id='tool-1',
                                               organization='workspace-1', environment='staging'))

    def test_unknown_matching_version_still_requires_supported_contract(self):
        self.tool.version = '2.0'
        self.envelope['tool_version'] = '2.0'
        self.assertFalse(self.allowed())


class ReviewerContractTests(unittest.TestCase):
    def setUp(self):
        self.action = SimpleNamespace(id='action-1', org_id='workspace-1', env='staging',
                                      requester_id='requester-1', policy_version=1, payload_hash='hash-1')
        self.approval = SimpleNamespace(action_id='action-1', org_id='workspace-1', env='staging',
                                        requester_id='requester-1', approver_id='reviewer-1',
                                        policy_version=1, payload_hash='hash-1')
        self.reviewer = SimpleNamespace(id='reviewer-1', org_id='workspace-1', active=1)

    def allowed(self, can_approve=True, has_access=True):
        return approval_reviewer_current(self.approval, self.action, self.reviewer,
                                         can_approve=can_approve, has_access=has_access)

    def test_independent_active_authorized_reviewer_matches(self):
        self.assertTrue(self.allowed())

    def test_revoked_authority_membership_or_account_blocks(self):
        self.assertFalse(self.allowed(can_approve=False))
        self.assertFalse(self.allowed(has_access=False))
        self.reviewer.active = 0
        self.assertFalse(self.allowed())

    def test_changed_approval_identity_binding_blocks(self):
        for field in ['action_id', 'org_id', 'env', 'requester_id', 'approver_id',
                      'policy_version', 'payload_hash']:
            original = getattr(self.approval, field)
            setattr(self.approval, field, 'changed')
            self.assertFalse(self.allowed(), field)
            setattr(self.approval, field, original)

    def test_self_review_or_wrong_workspace_blocks(self):
        self.reviewer.id = self.action.requester_id
        self.approval.approver_id = self.action.requester_id
        self.assertFalse(self.allowed())
        self.reviewer.id = self.approval.approver_id = 'reviewer-1'
        self.reviewer.org_id = 'other'
        self.assertFalse(self.allowed())

    def test_absent_reviewer_or_approval_blocks(self):
        self.reviewer = None
        self.assertFalse(self.allowed())
        self.approval = None
        self.assertFalse(self.allowed())


if __name__ == '__main__':
    unittest.main()
