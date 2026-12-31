"""Test the local CI/CD mirror runner and pre-push hook installer."""
import importlib.util
from pathlib import Path
import sys
import tempfile
import unittest

ROOT = Path(__file__).resolve().parents[1]
SPEC = importlib.util.spec_from_file_location("core_ci", ROOT / "scripts/ci.py")
assert SPEC and SPEC.loader
ci = importlib.util.module_from_spec(SPEC)
sys.modules[SPEC.name] = ci
SPEC.loader.exec_module(ci)


class CiTests(unittest.TestCase):
    def test_workflow_parity_passes_on_repo(self):
        result = ci.check_workflow_parity()
        self.assertTrue(result.passed, result.detail)

    def test_workflow_parity_fails_when_mismatched(self):
        with tempfile.TemporaryDirectory() as temporary:
            fake_workflow = Path(temporary) / "validate.yml"
            fake_workflow.write_text("run: echo unrelated\n", encoding="utf-8")
            result = ci.check_workflow_parity(fake_workflow)
            self.assertFalse(result.passed)

    def test_install_hook_idempotent_and_preserves_unmanaged_hook(self):
        with tempfile.TemporaryDirectory() as temporary:
            git_dir = Path(temporary) / ".git"
            git_dir.mkdir()
            hook_path = ci.install_hook(git_dir)
            self.assertTrue(hook_path.exists())
            content = hook_path.read_text(encoding="utf-8")
            self.assertIn(ci.HOOK_MARKER, content)
            self.assertIn("scripts/ci.py run", content)

            # Re-installing over a managed hook succeeds cleanly.
            self.assertEqual(ci.install_hook(git_dir), hook_path)

            # Overwriting an unmanaged hook is refused and content stays intact.
            hook_path.write_text("#!/bin/sh\necho custom\n", encoding="utf-8")
            with self.assertRaisesRegex(ValueError, "Existing unmanaged"):
                ci.install_hook(git_dir)
            self.assertEqual(hook_path.read_text(encoding="utf-8"), "#!/bin/sh\necho custom\n")
