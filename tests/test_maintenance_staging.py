"""Frozen helper tests must also run from checkouts below /workspace."""
import importlib.util
from pathlib import Path
import tempfile
import unittest

SPEC = importlib.util.spec_from_file_location("maintenance", Path(__file__).resolve().parents[1] / "scripts/validate-maintenance.py")
maintenance = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(maintenance)


class FoundryStaging(unittest.TestCase):
    def test_workspace_ancestor_does_not_filter_package_bytes(self):
        with tempfile.TemporaryDirectory() as temporary:
            package = Path(temporary) / "workspace" / "repo" / "okhp3-skill-foundry"
            tests = package / "tests"
            tests.mkdir(parents=True)
            original = tests / "validate-foundry-evidence.test.cjs"
            original.write_bytes(b"frozen test\r\n")
            evidence = package / "evidence.json"
            evidence.write_bytes(b'{"frozen": true}\r\n')
            with maintenance.staged_foundry_test(original) as staged:
                self.assertNotIn("workspace", staged.parts)
                self.assertEqual(staged.read_bytes(), original.read_bytes())
                self.assertEqual((staged.parent.parent / "evidence.json").read_bytes(), evidence.read_bytes())
                staged_root = staged.parent.parent
            self.assertFalse(staged_root.exists())
            self.assertEqual(original.read_bytes(), b"frozen test\r\n")


if __name__ == "__main__":
    unittest.main()
