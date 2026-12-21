import importlib.util
from pathlib import Path
import unittest

PATH = Path(__file__).resolve().parents[2] / 'backend/nexus/durable_waits.py'
SPEC = importlib.util.spec_from_file_location('durable_waits', PATH)
waits = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(waits)


class TimedCheckpointTests(unittest.TestCase):
    def test_initial_wait_records_one_deadline(self):
        state, started, ready = waits.checkpoint_wait({}, 60, 100.0)
        self.assertEqual(state, {'wait_started_at': 100.0, 'resume_at': 160.0})
        self.assertTrue(started)
        self.assertFalse(ready)

    def test_restart_and_early_polls_keep_original_deadline(self):
        state = {'wait_started_at': 100.0, 'resume_at': 160.0}
        saved = dict(state)
        for instant in [90.0, 100.0, 159.999]:
            result, started, ready = waits.checkpoint_wait(state, 60, instant)
            self.assertEqual(result, saved)
            self.assertFalse(started)
            self.assertFalse(ready)
        self.assertEqual(state, saved)

    def test_exact_deadline_and_later_are_ready(self):
        for instant in [160.0, 200.0]:
            self.assertTrue(waits.checkpoint_wait(
                {'wait_started_at': 100.0, 'resume_at': 160.0}, 60, instant)[2])

    def test_strict_delay_and_timestamp_bounds(self):
        for delay in [0, -1, 3601, True, '60', 1.5, None]:
            with self.assertRaises(ValueError):
                waits.checkpoint_wait({}, delay, 100.0)
        for timestamp in [-1, True, float('nan'), float('inf'), '100']:
            with self.assertRaises(ValueError):
                waits.checkpoint_wait({}, 60, timestamp)

    def test_inconsistent_or_nonfinite_persisted_state_is_rejected(self):
        for state in [None, [], {'resume_at': 160},
                      {'wait_started_at': 100, 'resume_at': 159},
                      {'wait_started_at': 100, 'resume_at': float('inf')},
                      {'wait_started_at': 100, 'resume_at': 160, 'extra': 1}]:
            with self.assertRaises(ValueError):
                waits.checkpoint_wait(state, 60, 160)

    def test_one_hour_boundary_and_unrepresentable_deadline(self):
        state, _, _ = waits.checkpoint_wait({}, 3600, 100)
        self.assertEqual(state['resume_at'], 3700)
        with self.assertRaises(ValueError):
            waits.checkpoint_wait({}, 1, 1e308)


if __name__ == '__main__':
    unittest.main()
