#!/usr/bin/env python3
"""Check tracked technology facts against current stable release sources."""

import json
import sys
from pathlib import Path
from urllib.request import Request, urlopen


ROOT = Path(__file__).resolve().parents[1]
MANIFEST = ROOT / "docs" / "technology-versions.json"


def get_json(url):
    request = Request(url, headers={"User-Agent": "3-years-with-chatgpt-version-check"})
    with urlopen(request, timeout=20) as response:
        return json.load(response)


def latest_for(check):
    if check.startswith("github-release:"):
        repository = check.split(":", 1)[1]
        release = get_json(f"https://api.github.com/repos/{repository}/releases/latest")
        return release["tag_name"].lstrip("v")
    if check.startswith("npm-package:"):
        package = check.split(":", 1)[1]
        metadata = get_json(f"https://registry.npmjs.org/{package}")
        return metadata["dist-tags"]["latest"]
    if check == "node-lts":
        releases = get_json("https://nodejs.org/dist/index.json")
        stable_lts = [
            release["version"].lstrip("v")
            for release in releases
            if release.get("lts") and "-" not in release["version"]
        ]
        if not stable_lts:
            raise RuntimeError("Could not find a stable Node.js LTS release")
        return max(
            stable_lts,
            key=lambda version: tuple(int(part) for part in version.split(".")),
        )
    if check == "python-feature":
        releases = get_json("https://peps.python.org/api/python-releases.json")["metadata"]
        stable = [
            version for version, metadata in releases.items()
            if metadata.get("status") in {"bugfix", "security"}
        ]
        if not stable:
            raise RuntimeError("Could not find a stable Python feature release")
        return max(stable, key=lambda version: tuple(int(part) for part in version.split(".")))
    if check in {"git", "dependabot", "format"}:
        return None
    raise RuntimeError(f"Unknown check type: {check}")


def main():
    manifest = json.loads(MANIFEST.read_text(encoding="utf-8"))
    drift = []
    checked = []
    for technology in manifest["technologies"]:
        expected = technology["latestStable"]
        actual = latest_for(technology["check"])
        if actual is None:
            continue
        checked.append((technology["name"], expected, actual))
        comparable_expected = expected.rsplit(".", 1)[0] if technology["check"] == "python-feature" else expected
        if comparable_expected != actual:
            drift.append((technology["name"], expected, actual))

    print(f"Version checks completed for {len(checked)} technologies.")
    for name, expected, actual in checked:
        print(f"- {name}: recorded {expected}, latest stable {actual}")
    if drift:
        print("\nTechnology version drift detected:")
        for name, expected, actual in drift:
            print(f"- {name}: update docs/technology-versions.json from {expected} to {actual}")
        return 1
    print("\nNo recorded release drift detected.")
    return 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Version check failed: {error}", file=sys.stderr)
        raise SystemExit(2)
