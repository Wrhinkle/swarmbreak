import json
import sys
import unittest
from pathlib import Path
from types import SimpleNamespace
from unittest.mock import patch

sys.path.insert(0, str(Path(__file__).resolve().parents[1]))
import pr_team


class FindingsOutageTest(unittest.TestCase):
    def test_upstream_outage_waits_without_a_review(self):
        result = SimpleNamespace(returncode=1, stdout=json.dumps({'error': {'code': 'MT-UPSTREAM-DOWN'}}), stderr='')
        with patch.object(pr_team, 'sh', return_value=result):
            with self.assertRaises(SystemExit) as stopped:
                pr_team.findings('local-test')
        self.assertEqual(stopped.exception.code, pr_team.WAITING)

    def test_other_errors_still_fail_and_success_returns_review(self):
        failure = SimpleNamespace(returncode=1, stdout='{"error":{"code":"OTHER"}}', stderr='details')
        with patch.object(pr_team, 'sh', return_value=failure):
            with self.assertRaises(SystemExit) as stopped:
                pr_team.findings('local-test')
        self.assertIn('details', stopped.exception.code)
        data = {'review_session': {'commit_sha': 'abc', 'review_complete': True}, 'findings': []}
        with patch.object(pr_team, 'sh', return_value=SimpleNamespace(returncode=0, stdout=json.dumps(data), stderr='')):
            self.assertEqual(pr_team.findings('local-test'), data)


if __name__ == '__main__':
    unittest.main()
