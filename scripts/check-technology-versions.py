#!/usr/bin/env python3
"""Check stable releases and optionally prepare runtime-pin updates.

Exit codes: 0 = current or prepared, 1 = update available, 2 = incomplete.
Incomplete checks never write updates. Installed tools and artifacts are untouched.
"""
import argparse
import copy
import gzip
import json
import os
import re
import sys
from datetime import datetime, timezone
from pathlib import Path
from urllib.parse import quote, urlparse
from urllib.request import Request, urlopen

ROOT = Path(__file__).resolve().parents[1]
PIN_FILES = {"python": ".python-version", "node-lts": ".node-version"}


def version_key(value):
    """Accept stable numeric releases and Git for Windows revision suffixes."""
    match = re.fullmatch(r"v?(\d+(?:\.\d+)*)(?:\.windows\.(\d+))?", value)
    if not match:
        raise ValueError(f"Not a stable release version: {value!r}")
    parts = tuple(map(int, match[1].split(".")))
    return parts + ((int(match[2]),) if match[2] else ())


def get_text(url):
    headers = {"User-Agent": "3-years-with-chatgpt-technology-audit", "Accept-Encoding": "gzip"}
    token = os.environ.get("GH_TOKEN") or os.environ.get("GITHUB_TOKEN")
    if token and urlparse(url).hostname == "api.github.com":
        headers["Authorization"] = f"Bearer {token}"
    with urlopen(Request(url, headers=headers), timeout=30) as response:
        body = response.read()
        if response.headers.get("Content-Encoding") == "gzip" or body[:2] == b"\x1f\x8b":
            body = gzip.decompress(body)
    return body.decode("utf-8")


def get_json(url):
    return json.loads(get_text(url))


def latest_for(check):
    if check.startswith("github-release:"):
        repository = check.split(":", 1)[1]
        release = get_json(f"https://api.github.com/repos/{repository}/releases/latest")
        if release.get("draft") or release.get("prerelease"):
            raise ValueError(f"Unstable release returned for {repository}")
        value = release["tag_name"].removeprefix("v")
    elif check == "python":
        # Full labels exclude alpha, beta and RC releases; compare numerically.
        page = get_text("https://www.python.org/downloads/")
        versions = re.findall(r">\s*Python (\d+\.\d+\.\d+)\s*<", page)
        value = max(versions, key=version_key)
    elif check in {"node-lts", "node-current"}:
        releases = get_json("https://nodejs.org/dist/index.json")
        versions = [r["version"].removeprefix("v") for r in releases
                    if re.fullmatch(r"v\d+\.\d+\.\d+", r["version"])
                    and (check == "node-current" or r.get("lts"))]
        value = max(versions, key=version_key)
    elif check == "git":
        page = get_text("https://git-scm.com/")
        match = re.search(r"Latest source release.*?(\d+\.\d+\.\d+)", page, re.S | re.I)
        if not match:
            raise ValueError("Git's official release marker was not found")
        value = match[1]
    elif check == "npm":
        value = get_json("https://registry.npmjs.org/npm/latest")["version"]
    elif check.startswith("npm-package:"):
        package = quote(check.split(":", 1)[1], safe="@")
        value = get_json(f"https://registry.npmjs.org/{package}/latest")["version"]
    elif check in {"manual", "managed", "standard", "provenance"}:
        return None
    else:
        raise ValueError(f"Unknown check type: {check}")
    version_key(value)
    return value


def audit(manifest, root, resolver=latest_for):
    rows, errors, cache = [], [], {}

    def add_row(name, check, previous, pin=None, pin_file=None):
        try:
            if check not in cache:
                cache[check] = resolver(check)
            latest = cache[check]
            if latest is None:
                return
            if previous is not None and version_key(latest) < version_key(previous):
                raise ValueError(f"Source regressed from {previous} to {latest}; refusing downgrade")
            if pin_file:
                pin = (root / pin_file).read_text(encoding="utf-8").strip()
            if pin is not None and version_key(latest) < version_key(pin):
                raise ValueError(f"Source {latest} is older than repository pin {pin}")
            rows.append({"name": name, "check": check, "previous": previous,
                         "latest": latest, "pin": pin, "pinFile": pin_file,
                         "changed": latest != previous or (pin is not None and pin != latest)})
        except Exception as error:
            errors.append(f"{name}: {error}")

    for item in manifest["technologies"]:
        add_row(item["name"], item["check"], item["latestStable"],
                pin_file=PIN_FILES.get(item["check"]))

    application = manifest.get("applicationDependencies")
    if application is not None:
        try:
            package = json.loads((root / "package.json").read_text(encoding="utf-8"))
            lock = json.loads((root / "package-lock.json").read_text(encoding="utf-8"))
            declared = {}
            for section in ("dependencies", "devDependencies", "optionalDependencies", "peerDependencies"):
                declared.update(package.get(section, {}))
            recorded = application["packages"]
            missing = sorted(declared.keys() - recorded.keys())
            removed = sorted(recorded.keys() - declared.keys())
            if missing:
                errors.append(f"Root npm inventory: missing direct dependencies: {', '.join(missing)}")
            if removed:
                errors.append(f"Root npm inventory: no longer declared: {', '.join(removed)}")
            for name in sorted(declared.keys() & recorded.keys()):
                entry = lock["packages"].get(f"node_modules/{name}", {})
                if "version" not in entry:
                    errors.append(f"{name}: no resolved version in package-lock.json")
                    continue
                add_row(name, f"npm-package:{name}", recorded[name].get("latestStable"),
                        pin=entry["version"])
        except Exception as error:
            errors.append(f"Root npm inventory: {error}")
    return rows, errors


def render_report(rows, errors):
    lines = ["# Technology release check", "",
             f"Report generated at (UTC): {datetime.now(timezone.utc).isoformat()}", "",
             "Machine versions and historical artifact producers remain audit evidence.",
             "A refreshed release reference is not an installed-tool upgrade.", "",
             "| Technology | Recorded stable | Latest stable | Repository pin or lock | Result |",
             "| --- | --- | --- | --- | --- |"]
    for row in rows:
        lines.append(f"| {row['name']} | {row['previous'] or 'not recorded'} | {row['latest']} | "
                     f"{row['pin'] or 'not pinned'} | {'update available' if row['changed'] else 'current'} |")
    if errors:
        lines += ["", "## Incomplete checks", ""] + [f"- {error}" for error in errors]
        lines += ["", "No update files were written. Retry after correcting source access or data."]
    lines += ["", "Python and Node LTS pins are candidates and must pass helper tests before merging.",
              "Root npm versions are read from the current lockfile; Dependabot owns package and lockfile updates.",
              "Dependabot also updates Action references. Git, npm, CLI and WeasyPrint require the",
              "review steps in docs/technology-audit.md. Standards are reviewed quarterly.", ""]
    return "\n".join(lines)


def prepare_updates(manifest, rows, root, manifest_path):
    # npm lock drift is reported, but it must not create metadata-only date churn.
    if not any(row["latest"] != row["previous"] or
               (row["pinFile"] and row["pin"] != row["latest"]) for row in rows):
        return False
    updated = copy.deepcopy(manifest)
    by_check = {row["check"]: row for row in rows}
    for item in updated["technologies"]:
        if item["check"] in by_check:
            item["latestStable"] = by_check[item["check"]]["latest"]
    application = updated.get("applicationDependencies")
    if application is not None:
        for name, item in application["packages"].items():
            if f"npm-package:{name}" in by_check:
                item["latestStable"] = by_check[f"npm-package:{name}"]["latest"]
        application["releasesCheckedOn"] = datetime.now(timezone.utc).date().isoformat()
    updated["releasesCheckedOn"] = datetime.now(timezone.utc).date().isoformat()
    payloads = {manifest_path: json.dumps(updated, indent=2, ensure_ascii=False) + "\n"}
    for row in rows:
        if row["pinFile"]:
            payloads[root / row["pinFile"]] = row["latest"] + "\n"
    # All sources and pins have been validated before the first write.
    for path, content in payloads.items():
        if path.read_text(encoding="utf-8") != content:
            path.write_text(content, encoding="utf-8", newline="\n")
    return True


def main(argv=None):
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--update", action="store_true", help="Prepare manifest and runtime-pin changes")
    parser.add_argument("--report", type=Path, help="Write a Markdown check report")
    parser.add_argument("--root", type=Path, default=ROOT, help=argparse.SUPPRESS)
    args = parser.parse_args(argv)
    manifest_path = args.root / "docs" / "technology-versions.json"
    manifest = json.loads(manifest_path.read_text(encoding="utf-8"))
    rows, errors = audit(manifest, args.root)
    report = render_report(rows, errors)
    print(report)
    if args.report:
        args.report.write_text(report, encoding="utf-8", newline="\n")
    if errors:
        return 2
    if args.update:
        prepare_updates(manifest, rows, args.root, manifest_path)
        return 0
    return 1 if any(row["changed"] for row in rows) else 0


if __name__ == "__main__":
    try:
        raise SystemExit(main())
    except Exception as error:
        print(f"Version check failed: {error}", file=sys.stderr)
        raise SystemExit(2)
