import subprocess
import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from services import repository_resolver as resolver

URL = "https://github.com/Pourushkashyap/AgentForge"


def _completed():
    return subprocess.CompletedProcess(args=[], returncode=0)


class CloneRepositoryTests(unittest.TestCase):
    def setUp(self):
        self._tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self._tmp.cleanup)
        self.repo_dir = Path(self._tmp.name) / "repositories"
        self.repo_dir.mkdir(parents=True)
        self.created_dests = []
        self.commands = []

        # An existing valid clone that must never be touched by cleanup.
        self.sentinel = self.repo_dir / "existing-valid-repo"
        self.sentinel.mkdir()
        (self.sentinel / "keep.txt").write_text("valid", encoding="utf-8")

        patcher = patch.object(resolver, "REPOSITORY_DIR", self.repo_dir)
        patcher.start()
        self.addCleanup(patcher.stop)

    def _make_clone(self, destination: Path, *, checkout_ok: bool = True):
        destination.mkdir(parents=True)
        self.created_dests.append(destination)
        (destination / ".git").mkdir()
        (destination / "file.py").write_text(
            "x = 1\n" if checkout_ok else "", encoding="utf-8"
        )

    def _assert_sentinel_untouched(self):
        self.assertTrue((self.sentinel / "keep.txt").exists())
        self.assertEqual(
            (self.sentinel / "keep.txt").read_text(encoding="utf-8"), "valid"
        )

    def test_successful_clone_and_checkout_removes_git_dir(self):
        def fake_run(cmd, **kwargs):
            self.commands.append(cmd)
            if "clone" in cmd:
                self._make_clone(Path(cmd[-1]))
            return _completed()

        with patch.object(resolver.subprocess, "run", side_effect=fake_run):
            result = resolver._clone_repository(URL)

        self.assertTrue(result.exists())
        self.assertFalse((result / ".git").exists())
        self.assertEqual(
            (result / "file.py").read_text(encoding="utf-8"), "x = 1\n"
        )
        # Both phases enable long paths (deep trees on Windows).
        for cmd in self.commands:
            self.assertIn("core.longpaths=true", cmd)
        self._assert_sentinel_untouched()

    def test_checkout_failure_retries_once_with_fresh_destination(self):
        attempts = {"checkout": 0}

        def fake_run(cmd, **kwargs):
            self.commands.append(cmd)
            if "clone" in cmd:
                self._make_clone(Path(cmd[-1]))
                return _completed()
            attempts["checkout"] += 1
            if attempts["checkout"] == 1:
                raise subprocess.CalledProcessError(
                    128,
                    cmd,
                    stderr=(
                        "error: unable to write file "
                        "backend2/tests/test_workflow.py\n"
                        "fatal: unable to checkout working tree"
                    ),
                )
            return _completed()

        with patch.object(resolver.subprocess, "run", side_effect=fake_run):
            result = resolver._clone_repository(URL)

        self.assertEqual(len(self.created_dests), 2)
        first_dest, second_dest = self.created_dests
        self.assertNotEqual(first_dest, second_dest)
        self.assertFalse(first_dest.exists(), "failed attempt must be cleaned up")
        self.assertEqual(result, second_dest)
        self.assertTrue(result.exists())
        self._assert_sentinel_untouched()

    def test_clone_failure_is_not_retried_and_reports_phase_and_exit_code(self):
        def fake_run(cmd, **kwargs):
            self.commands.append(cmd)
            destination = Path(cmd[-1])
            destination.mkdir(parents=True)
            self.created_dests.append(destination)
            raise subprocess.CalledProcessError(
                128, cmd, stderr="fatal: repository not found"
            )

        with patch.object(resolver.subprocess, "run", side_effect=fake_run):
            with self.assertRaises(RuntimeError) as ctx:
                resolver._clone_repository(URL)

        message = str(ctx.exception)
        self.assertIn("clone failed (git exit 128)", message)
        self.assertIn("repository not found", message)
        self.assertIn(URL, message)
        self.assertEqual(len(self.commands), 1, "clone phase must not retry")
        self.assertFalse(self.created_dests[0].exists())
        self._assert_sentinel_untouched()

    def test_repeated_checkout_failure_cleans_up_and_reports(self):
        def fake_run(cmd, **kwargs):
            self.commands.append(cmd)
            if "clone" in cmd:
                self._make_clone(Path(cmd[-1]), checkout_ok=False)
                return _completed()
            raise subprocess.CalledProcessError(
                128, cmd, stderr="error: unable to write file x.py"
            )

        with patch.object(resolver.subprocess, "run", side_effect=fake_run):
            with self.assertRaises(RuntimeError) as ctx:
                resolver._clone_repository(URL)

        message = str(ctx.exception)
        self.assertIn("checkout failed (git exit 128)", message)
        self.assertIn("unable to write file x.py", message)
        self.assertEqual(len(self.created_dests), 2)
        for dest in self.created_dests:
            self.assertFalse(dest.exists(), f"partial clone left behind: {dest}")
        self._assert_sentinel_untouched()

    def test_clone_timeout_cleans_up_and_reports_phase(self):
        def fake_run(cmd, **kwargs):
            destination = Path(cmd[-1])
            destination.mkdir(parents=True)
            self.created_dests.append(destination)
            raise subprocess.TimeoutExpired(cmd, timeout=300)

        with patch.object(resolver.subprocess, "run", side_effect=fake_run):
            with self.assertRaises(RuntimeError) as ctx:
                resolver._clone_repository(URL)

        self.assertIn("clone timed out", str(ctx.exception))
        self.assertFalse(self.created_dests[0].exists())
        self._assert_sentinel_untouched()

    def test_remove_tree_handles_readonly_files(self):
        tree = Path(self._tmp.name) / "clone-with-readonly"
        (tree / ".git" / "objects" / "pack").mkdir(parents=True)
        pack_file = tree / ".git" / "objects" / "pack" / "pack-abc.idx"
        pack_file.write_text("pack", encoding="utf-8")
        pack_file.chmod(0o444)

        try:
            removed = resolver._remove_tree(tree)
        finally:
            if pack_file.exists():
                pack_file.chmod(0o666)

        self.assertTrue(removed)
        self.assertFalse(tree.exists())


if __name__ == "__main__":
    unittest.main()
