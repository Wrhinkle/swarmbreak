import errno
import tempfile
import subprocess
import unittest
from pathlib import Path
from unittest.mock import patch

import builder


class BuilderCapacityTest(unittest.TestCase):
    def test_failed_checkout_reports_capacity_and_preserves_partial_work_for_safe_retry(self):
        with tempfile.TemporaryDirectory() as directory:
            tree = Path(directory) / 'issue'
            tree.mkdir()
            screenshot = tree / 'screenshot.png'
            screenshot.write_bytes(b'preserve')
            with patch.object(builder, 'sh', side_effect=SystemExit('git failed: No space left on device')) as git:
                with self.assertRaises(SystemExit) as failure:
                    builder.add_worktree(tree, '-q', '-B', 'fix/issue-486', tree, 'origin/main')
            message = str(failure.exception)
            self.assertIn('bytes available', message)
            self.assertIn('inspect', message.lower())
            self.assertIn('No space left on device', message)
            self.assertEqual(screenshot.read_bytes(), b'preserve')
            git.assert_called_once()
            # Once the host has inspected and recovered the incomplete checkout, a fresh add works.
            with patch.object(builder, 'sh') as git:
                builder.add_worktree(tree, '-q', '-B', 'fix/issue-486', tree, 'origin/main')
                git.assert_called_once()

    def test_retry_after_capacity_recovery_creates_worktree(self):
        with tempfile.TemporaryDirectory() as directory:
            root = Path(directory) / 'repo'
            root.mkdir()
            def git(*args):
                return subprocess.run([*map(str, args)], cwd=root, check=True,
                                      capture_output=True, text=True)
            git('git', 'init', '-q')
            git('git', 'config', 'user.name', 'Test')
            git('git', 'config', 'user.email', 'test@example.invalid')
            (root / 'tracked.txt').write_text('preserved')
            git('git', 'add', 'tracked.txt')
            git('git', 'commit', '-qm', 'initial')
            tree = Path(directory) / 'checkout'
            with patch.object(builder, 'sh', side_effect=SystemExit('No space left on device')):
                with self.assertRaises(SystemExit):
                    builder.add_worktree(tree, '-q', '--detach', tree, 'HEAD')
            with patch.object(builder, 'sh', side_effect=git):
                builder.add_worktree(tree, '-q', '--detach', tree, 'HEAD')
            self.assertEqual((tree / 'tracked.txt').read_text(), 'preserved')

    def test_other_checkout_failure_is_unchanged(self):
        with patch.object(builder, 'sh', side_effect=SystemExit('permission denied')):
            with self.assertRaisesRegex(SystemExit, 'permission denied'):
                builder.add_worktree(Path('/tmp/example'), '-q', 'example')

    def test_enospc_oserror_is_reported(self):
        with patch.object(builder, 'sh', side_effect=OSError(errno.ENOSPC, 'disk full')):
            with self.assertRaisesRegex(SystemExit, 'bytes available'):
                builder.add_worktree(Path('/tmp/example'), '-q', 'example')
