import unittest
from datetime import datetime, timezone

from manager import opened


class ReserveDiagnosticTest(unittest.TestCase):
    def test_missing_reserve_identifies_next_run(self):
        schedule = {'runId': '2026-11-11', 'opensAt': '2026-11-11T13:00:00Z',
                    'nextOpensAt': '2026-11-12T13:00:00Z', 'runUrl': '/runs/2026-11-11/run.json'}
        with self.assertRaisesRegex(ValueError, 'Build and open run 2026-11-12 first'):
            opened(schedule, '2026-11-13', datetime(2026, 11, 11, 14, tzinfo=timezone.utc))


if __name__ == '__main__':
    unittest.main()
