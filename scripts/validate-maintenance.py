#!/usr/bin/env python3
"""Run maintenance and bundled-helper tests without installing dependencies."""
import ast
import json
import os
from pathlib import Path
import subprocess
import sys

ROOT = Path(__file__).resolve().parents[1]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    files = [ROOT / p for p in subprocess.check_output(
        ["git", "ls-files", "--cached", "--others", "--exclude-standard", "-z"], cwd=ROOT
    ).decode().split("\0") if p]
    for path in files:
        if path.suffix == ".py":
            ast.parse(path.read_text(encoding="utf-8-sig"), filename=str(path))
        elif path.suffix == ".json":
            json.loads(path.read_text(encoding="utf-8-sig"))
    tests = sorted(p for p in files if p.suffix == ".py" and p.name.startswith("test_"))
    node_tests = sorted(p for p in files if p.name.endswith((".test.mjs", ".test.cjs")))
    env = dict(os.environ, PYTHONUTF8="1", PYTHONDONTWRITEBYTECODE="1")
    failures = []
    for path in tests + node_tests:
        command = [sys.executable, str(path)] if path.suffix == ".py" else ["node", "--test", str(path)]
        donor_mirror = path.parent.parent.parent.parent / ".agents/skills/okhp3-skill-foundry"
        if path.name == "validate-foundry-evidence.test.cjs" and not donor_mirror.exists():
            # This frozen donor package assumes a second promotion mirror that
            # does not exist here. Keep its signed-off hash evidence unchanged.
            command = ["node", "--test", "--test-skip-pattern=accepts the synchronized project-local Foundry mirror", str(path)]
            print("SKIP Foundry optional promotion-mirror test: mirror is absent; seven package integrity tests still run.")
        result = subprocess.run(command, cwd=path.parent.parent, env=env, capture_output=True, text=True, encoding="utf-8")
        print(f"{'PASS' if result.returncode == 0 else 'FAIL'} {path.relative_to(ROOT)}", flush=True)
        if result.returncode:
            failures.append(str(path.relative_to(ROOT)))
            print(result.stdout + result.stderr)
    print(f"{len(tests)} Python test files, {len(node_tests)} Node test files; {len(failures)} failures.")
    return bool(failures)


if __name__ == "__main__":
    raise SystemExit(main())
