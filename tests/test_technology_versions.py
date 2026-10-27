"""Regression tests for patch upgrades, release filtering and failure safety."""
import contextlib
import gzip
import importlib.util
import io
import json
import os
from pathlib import Path
import tempfile
import unittest
from unittest.mock import patch

SPEC = importlib.util.spec_from_file_location("versions", Path(__file__).resolve().parents[1] / "scripts/check-technology-versions.py")
versions = importlib.util.module_from_spec(SPEC)
SPEC.loader.exec_module(versions)


class ReleaseTests(unittest.TestCase):
    def test_python_tracks_patch_and_excludes_prereleases(self):
        html = "<a>Python 3.9.99</a><a>Python 3.14.7</a><a>Python 3.15.0rc1</a><a>Python 3.14.6</a>"
        with patch.object(versions, "get_text", return_value=html):
            self.assertEqual(versions.latest_for("python"), "3.14.7")

    def test_python_empty_source_is_error(self):
        with patch.object(versions, "get_text", return_value="<html>unavailable</html>"):
            with self.assertRaises(ValueError):
                versions.latest_for("python")

    def test_node_current_and_lts_are_separate(self):
        releases = [{"version": "v24.9.0", "lts": "Krypton"},
                    {"version": "v26.9.0", "lts": False},
                    {"version": "v24.21.0", "lts": "Krypton"},
                    {"version": "v28.0.0-rc.1", "lts": False}]
        with patch.object(versions, "get_json", return_value=releases):
            self.assertEqual(versions.latest_for("node-lts"), "24.21.0")
            self.assertEqual(versions.latest_for("node-current"), "26.9.0")

    def test_github_rejects_drafts_and_prereleases(self):
        for flag in ("draft", "prerelease"):
            with self.subTest(flag=flag), patch.object(versions, "get_json", return_value={"tag_name": "v71.0", flag: True}):
                with self.assertRaises(ValueError):
                    versions.latest_for("github-release:Kozea/WeasyPrint")

    def test_github_rejects_malformed_version(self):
        with patch.object(versions, "get_json", return_value={"tag_name": "v72.0rc1"}):
            with self.assertRaises(ValueError):
                versions.latest_for("github-release:Kozea/WeasyPrint")

    def test_windows_revision_sorting(self):
        self.assertGreater(versions.version_key("2.55.0.windows.10"), versions.version_key("2.55.0.windows.5"))

    def test_git_marker_and_missing_marker(self):
        with patch.object(versions, "get_text", return_value="Latest source release <span>2.55.0</span>"):
            self.assertEqual(versions.latest_for("git"), "2.55.0")
        with patch.object(versions, "get_text", return_value="unavailable"):
            with self.assertRaises(ValueError):
                versions.latest_for("git")

    def test_unknown_check_is_not_silently_skipped(self):
        with self.assertRaises(ValueError):
            versions.latest_for("typo")

    def test_scoped_npm_package_uses_official_registry(self):
        with patch.object(versions, "get_json", return_value={"version": "6.1.2"}) as fetched:
            self.assertEqual(versions.latest_for("npm-package:@vitejs/plugin-react"), "6.1.2")
            fetched.assert_called_once_with("https://registry.npmjs.org/@vitejs%2Fplugin-react/latest")

    def test_npm_latest_must_be_a_stable_version(self):
        with patch.object(versions, "get_json", return_value={"version": "7.0.0-beta.1"}):
            with self.assertRaises(ValueError):
                versions.latest_for("npm-package:fixture")

    def test_gzip_and_token_host_boundary(self):
        class Response(io.BytesIO):
            headers = {"Content-Encoding": "gzip"}
        for url, authorized in [("https://api.github.com/repos/test/repo/releases/latest", True),
                                ("https://www.python.org/downloads/", False),
                                ("https://registry.npmjs.org/@vitejs%2Fplugin-react/latest", False)]:
            with patch.dict(os.environ, {"GH_TOKEN": "fixture-token"}), patch.object(
                versions, "urlopen", return_value=Response(gzip.compress(b'{"ok":true}'))
            ) as opened:
                self.assertEqual(versions.get_json(url), {"ok": True})
                self.assertEqual(opened.call_args.args[0].has_header("Authorization"), authorized)


class UpdateTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / "docs").mkdir()
        (self.root / ".python-version").write_text("3.14.6\n")
        (self.root / ".node-version").write_text("24.20.0\n")
        self.path = self.root / "docs/technology-versions.json"
        self.manifest = {"auditedOn": "2026-09-18", "technologies": [
            {"name": "Python", "current": "3.13.14 local snapshot", "latestStable": "3.14.6", "check": "python"},
            {"name": "Node", "current": "24.11.1 local snapshot", "latestStable": "24.20.0", "check": "node-lts"}]}
        self.path.write_text(json.dumps(self.manifest))

    def test_patch_updates_real_pins_and_preserves_observations(self):
        resolver = lambda check: {"python": "3.14.7", "node-lts": "24.21.0"}[check]
        rows, errors = versions.audit(self.manifest, self.root, resolver)
        self.assertEqual(errors, [])
        versions.prepare_updates(self.manifest, rows, self.root, self.path)
        updated = json.loads(self.path.read_text())
        self.assertEqual((self.root / ".python-version").read_text(), "3.14.7\n")
        self.assertEqual((self.root / ".node-version").read_text(), "24.21.0\n")
        self.assertEqual(updated["technologies"][0]["current"], "3.13.14 local snapshot")
        self.assertEqual(updated["auditedOn"], self.manifest["auditedOn"])
        rows, errors = versions.audit(updated, self.root, resolver)
        before = self.path.read_bytes()
        self.assertFalse(versions.prepare_updates(updated, rows, self.root, self.path))
        self.assertEqual(self.path.read_bytes(), before)

    def test_source_downgrade_fails(self):
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "3.0.0")
        self.assertEqual(rows, [])
        self.assertEqual(len(errors), 2)

    def test_newer_pin_cannot_be_downgraded(self):
        (self.root / ".python-version").write_text("3.14.9\n")
        _, errors = versions.audit(self.manifest, self.root, lambda check: "3.14.7" if check == "python" else "24.21.0")
        self.assertIn("older than repository pin", errors[0])

    def test_failure_checks_remaining_sources(self):
        seen = []
        def resolver(check):
            seen.append(check)
            if check == "python":
                raise OSError("source unavailable")
            return "24.21.0"
        rows, errors = versions.audit(self.manifest, self.root, resolver)
        self.assertEqual(seen, ["python", "node-lts"])
        self.assertEqual(len(rows), 1)
        self.assertEqual(len(errors), 1)

    def test_incomplete_cli_writes_report_but_no_updates(self):
        before = {p: p.read_bytes() for p in self.root.rglob("*") if p.is_file()}
        report = self.root / "report.md"
        with patch.object(versions, "audit", return_value=([], ["API unavailable"])), contextlib.redirect_stdout(io.StringIO()):
            result = versions.main(["--root", str(self.root), "--update", "--report", str(report)])
        self.assertEqual(result, 2)
        self.assertIn("Incomplete checks", report.read_text())
        self.assertTrue(all(p.read_bytes() == content for p, content in before.items()))

    def test_check_only_reports_drift_without_writing(self):
        before = self.path.read_bytes()
        with patch.object(versions, "audit", return_value=([{"name": "Python", "previous": "3.14.6", "latest": "3.14.7", "pin": "3.14.6", "changed": True}], [])), contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(versions.main(["--root", str(self.root)]), 1)
        self.assertEqual(self.path.read_bytes(), before)


class ApplicationTests(unittest.TestCase):
    def setUp(self):
        self.directory = tempfile.TemporaryDirectory()
        self.addCleanup(self.directory.cleanup)
        self.root = Path(self.directory.name)
        (self.root / "docs").mkdir()
        self.path = self.root / "docs/technology-versions.json"
        self.package_path = self.root / "package.json"
        self.lock_path = self.root / "package-lock.json"
        self.package = {"dependencies": {"@scope/fixture": "^1.0.0"}}
        self.lock = {"packages": {"": self.package, "node_modules/@scope/fixture": {"version": "1.2.0"}}}
        self.manifest = {"technologies": [], "applicationDependencies": {
            "observedOn": "2026-09-20", "sourceCommit": "historical-source",
            "packages": {"@scope/fixture": {"declared": "^1.0.0", "locked": "1.0.0", "latestStable": "1.1.0"}}
        }}
        self.save()

    def save(self):
        for path, value in ((self.path, self.manifest), (self.package_path, self.package), (self.lock_path, self.lock)):
            path.write_text(json.dumps(value), encoding="utf-8")

    def test_actual_lock_version_is_reported_instead_of_snapshot(self):
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "1.3.0")
        self.assertEqual(errors, [])
        self.assertEqual(rows[0]["pin"], "1.2.0")
        self.assertTrue(rows[0]["changed"])
        report = versions.render_report(rows, errors)
        self.assertIn("| @scope/fixture | 1.1.0 | 1.3.0 | 1.2.0 | update available |", report)
        self.assertIn("Dependabot owns package and lockfile updates", report)

    def test_missing_inventory_and_unresolved_lock_are_incomplete(self):
        self.package["devDependencies"] = {"new-fixture": "^1.0.0"}
        self.lock["packages"].pop("node_modules/@scope/fixture")
        self.save()
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "1.3.0")
        self.assertEqual(rows, [])
        self.assertTrue(any("missing direct dependencies: new-fixture" in error for error in errors))
        self.assertTrue(any("no resolved version" in error for error in errors))

    def test_removed_direct_dependency_requires_inventory_review(self):
        self.package["dependencies"] = {}
        self.save()
        _, errors = versions.audit(self.manifest, self.root, lambda _: "1.3.0")
        self.assertIn("Root npm inventory: no longer declared: @scope/fixture", errors)

    def test_npm_source_cannot_downgrade_current_lock(self):
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "1.1.0")
        self.assertEqual(rows, [])
        self.assertIn("older than repository pin 1.2.0", errors[0])

    def test_reference_updates_leave_npm_files_and_observations_unchanged(self):
        before = {path: path.read_bytes() for path in (self.package_path, self.lock_path)}
        observed = dict(self.manifest["applicationDependencies"])
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "1.3.0")
        self.assertEqual(errors, [])
        self.assertTrue(versions.prepare_updates(self.manifest, rows, self.root, self.path))
        updated = json.loads(self.path.read_text(encoding="utf-8"))
        application = updated["applicationDependencies"]
        self.assertEqual(application["observedOn"], observed["observedOn"])
        self.assertEqual(application["sourceCommit"], observed["sourceCommit"])
        self.assertEqual(application["packages"]["@scope/fixture"]["locked"], "1.0.0")
        self.assertEqual(application["packages"]["@scope/fixture"]["latestStable"], "1.3.0")
        self.assertTrue(all(path.read_bytes() == content for path, content in before.items()))
        rows, errors = versions.audit(updated, self.root, lambda _: "1.3.0")
        self.assertTrue(rows[0]["changed"])  # Dependabot still owns the outdated lock.
        metadata = self.path.read_bytes()
        self.assertFalse(versions.prepare_updates(updated, rows, self.root, self.path))
        self.assertEqual(self.path.read_bytes(), metadata)

    def test_unrecorded_npm_release_is_explicit_in_report(self):
        self.manifest["applicationDependencies"]["packages"]["@scope/fixture"].pop("latestStable")
        rows, errors = versions.audit(self.manifest, self.root, lambda _: "1.2.0")
        self.assertEqual(errors, [])
        self.assertIn("| not recorded | 1.2.0 | 1.2.0 |", versions.render_report(rows, errors))


if __name__ == "__main__":
    unittest.main()
