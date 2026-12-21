import importlib.util
import tempfile
import unittest
from concurrent.futures import ThreadPoolExecutor
from pathlib import Path


SCRIPT = Path(__file__).resolve().parents[1] / "scripts" / "workflow_lock.py"
SPEC = importlib.util.spec_from_file_location("workflow_lock", SCRIPT)
workflow_lock = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(workflow_lock)


class WorkflowLockTests(unittest.TestCase):
    def setUp(self):
        self.temp = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp.cleanup)
        self.project = Path(self.temp.name)
        (self.project / ".specify").mkdir()

    def test_only_one_workflow_can_hold_lock_and_release_allows_next(self):
        token = workflow_lock.acquire(self.project)
        with self.assertRaisesRegex(ValueError, "Another Multi-Sites workflow"):
            workflow_lock.acquire(self.project)
        workflow_lock.release(self.project, token)
        next_token = workflow_lock.acquire(self.project)
        workflow_lock.release(self.project, next_token)

    def test_wrong_owner_cannot_release_lock(self):
        token = workflow_lock.acquire(self.project)
        with self.assertRaisesRegex(ValueError, "does not match"):
            workflow_lock.release(self.project, "wrong")
        with self.assertRaisesRegex(ValueError, "Another Multi-Sites workflow"):
            workflow_lock.acquire(self.project)
        workflow_lock.release(self.project, token)

    def test_projects_have_independent_locks(self):
        other = self.project / "other"
        (other / ".specify").mkdir(parents=True)
        first = workflow_lock.acquire(self.project)
        second = workflow_lock.acquire(other)
        workflow_lock.release(self.project, first)
        workflow_lock.release(other, second)

    def test_simultaneous_acquisitions_do_not_both_succeed(self):
        def acquire():
            try:
                return workflow_lock.acquire(self.project)
            except ValueError:
                return None

        with ThreadPoolExecutor(max_workers=2) as executor:
            tokens = list(executor.map(lambda _: acquire(), range(2)))
        acquired = [token for token in tokens if token is not None]
        self.assertEqual(len(acquired), 1)
        workflow_lock.release(self.project, acquired[0])

    def test_invalid_project_does_not_create_lock(self):
        with self.assertRaisesRegex(ValueError, "Not a Spec Kit project"):
            workflow_lock.acquire(self.project / "missing")

    def test_unexpected_lock_contents_are_not_deleted(self):
        token = workflow_lock.acquire(self.project)
        unexpected = workflow_lock.lock_directory(self.project) / "unexpected"
        unexpected.write_text("keep", encoding="utf-8")
        with self.assertRaisesRegex(ValueError, "Unexpected files"):
            workflow_lock.release(self.project, token)
        self.assertEqual(unexpected.read_text(encoding="utf-8"), "keep")
        unexpected.unlink()
        workflow_lock.release(self.project, token)


if __name__ == "__main__":
    unittest.main()
