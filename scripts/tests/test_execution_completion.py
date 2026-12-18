from pathlib import Path
import sys
from types import SimpleNamespace
import unittest

sys.path.insert(0, str(Path(__file__).resolve().parents[2] / 'backend'))
from nexus.execution_completion import completion_state


class CompletionTests(unittest.TestCase):
    def setUp(self):
        self.action = SimpleNamespace(status='executing', attempts=1, lease_until=100.0)

    def state(self, timestamp=99.0):
        return completion_state(self.action, attempt=1, lease_until=100.0, timestamp=timestamp)

    def test_current_unexpired_claim_accepts_completion(self):
        self.assertEqual(self.state(), 'current')

    def test_expiry_includes_exact_boundary(self):
        self.assertEqual(self.state(100.0), 'expired')
        self.assertEqual(self.state(101.0), 'expired')

    def test_changed_status_attempt_or_lease_is_superseded(self):
        for field, value in [('status', 'verified'), ('status', 'outcome_unknown'),
                             ('status', 'failed'), ('attempts', 2), ('lease_until', 101.0)]:
            original = getattr(self.action, field)
            setattr(self.action, field, value)
            self.assertEqual(self.state(), 'superseded')
            setattr(self.action, field, original)

    def test_missing_action_is_superseded(self):
        self.assertEqual(completion_state(None, attempt=1, lease_until=100.0, timestamp=99.0), 'superseded')


if __name__ == '__main__':
    unittest.main()
