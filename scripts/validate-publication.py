#!/usr/bin/env python3
"""Validate the static publication files emitted by a production build."""

from __future__ import annotations

import argparse
import html
import re
import sys
from pathlib import Path
from urllib.parse import unquote, urljoin, urlsplit


BASE_PATH = "/3-years-with-chatgpt/"
BASE_HREF_PATTERN = re.compile(
    r"""<base\b[^>]*\bhref\s*=\s*["']([^"']+)["']""", re.IGNORECASE
)
RESOURCE_URL_PATTERN = re.compile(
    r"""\b(?:src|href)\s*=\s*["']([^"']+)["']""", re.IGNORECASE
)
CHAPTER_IMAGES = tuple(
    f"assets/social-series/3-years-with-chatgpt-part{number:02d}.png"
    for number in range(1, 9)
)


def validate_entrypoint(
    name: str, content: str, dist: Path
) -> tuple[list[str], set[str]]:
    errors: list[str] = []
    base_match = BASE_HREF_PATTERN.search(content)
    base_href = html.unescape(base_match.group(1)) if base_match else None
    if base_href != BASE_PATH:
        errors.append(
            f"{name} must set its base URL to {BASE_PATH} for direct Pages paths."
        )

    local_resources: set[str] = set()
    for raw_url in RESOURCE_URL_PATTERN.findall(content):
        value = html.unescape(raw_url.strip())
        if not value or value.startswith(("#", "//")):
            continue

        parsed = urlsplit(value)
        if parsed.scheme or parsed.netloc:
            continue

        path = unquote(parsed.path)
        if not path:
            continue

        if path.startswith("/"):
            if not path.startswith(BASE_PATH):
                errors.append(
                    f"{name} contains an unprefixed root URL: {value}"
                )
                continue
            resolved_path = path
        else:
            # GitHub Pages may serve this document for a nested request path.
            # The <base> element keeps relative public assets anchored at the
            # repository root instead of the requested deep-link directory.
            resolved_path = urlsplit(urljoin(base_href or "", path)).path
            if not resolved_path.startswith(BASE_PATH):
                errors.append(
                    f"{name} resource does not resolve under {BASE_PATH}: {value}"
                )
                continue

        relative_path = resolved_path[len(BASE_PATH) :]
        if not relative_path or relative_path.endswith("/"):
            continue

        resource_path = (dist / relative_path).resolve()
        if not resource_path.is_relative_to(dist.resolve()):
            errors.append(
                f"{name} resource escapes the publication directory: {value}"
            )
            continue

        if not resource_path.is_file():
            errors.append(
                f"{name} references a missing Pages asset: "
                f"{value} (expected dist/{relative_path})"
            )
            continue

        local_resources.add(resolved_path)

    return errors, local_resources


def validate(dist: Path, require_404: bool = False) -> list[str]:
    errors: list[str] = []

    if not dist.is_dir():
        return [f"Build directory does not exist: {dist}"]

    missing_images = [
        path for path in CHAPTER_IMAGES if not (dist / path).is_file()
    ]
    if missing_images:
        errors.append(
            "Missing chapter images: " + ", ".join(missing_images)
        )

    for extension in ("pdf", "docx"):
        emitted = sorted(dist.rglob(f"*.{extension}"))
        if not emitted:
            errors.append(f"Missing publication download: *.{extension}")

    index_path = dist / "index.html"
    if not index_path.is_file():
        errors.append("Missing production entrypoint: index.html")
        return errors

    fallback_path = dist / "404.html"
    if require_404 and not fallback_path.is_file():
        errors.append("Missing GitHub Pages fallback entrypoint: 404.html")

    index_content = index_path.read_text(encoding="utf-8")
    entrypoints = [("index.html", index_content)]
    if fallback_path.is_file():
        fallback_content = fallback_path.read_text(encoding="utf-8")
        if fallback_content != index_content:
            errors.append(
                "404.html must be an exact copy of index.html so direct paths "
                "load the same application entrypoint."
            )
        entrypoints.append(("404.html", fallback_content))

    resources_by_entrypoint: dict[str, set[str]] = {}
    for name, content in entrypoints:
        entrypoint_errors, resources = validate_entrypoint(name, content, dist)
        errors.extend(entrypoint_errors)
        resources_by_entrypoint[name] = resources

    if "404.html" in resources_by_entrypoint and (
        resources_by_entrypoint["404.html"] != resources_by_entrypoint["index.html"]
    ):
        errors.append(
            "404.html does not reference the same local assets as index.html."
        )

    # Vite puts the production base in the JS bundle used to construct the
    # chapter image URLs. Checking the bundle catches a base-path regression
    # even when the entrypoint itself still contains a prefixed asset URL.
    bundles = sorted((dist / "assets").glob("*.js"))
    if not bundles:
        errors.append("Missing production JavaScript bundle: assets/*.js")
    bundle_text = "\n".join(
        bundle.read_text(encoding="utf-8") for bundle in bundles
    )
    if BASE_PATH.rstrip("/") not in bundle_text:
        errors.append(
            f"Production JavaScript does not use the GitHub Pages base path: {BASE_PATH}"
        )

    return errors


def main(argv: list[str]) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("dist", nargs="?", type=Path, default=Path("dist"))
    parser.add_argument(
        "--require-404",
        action="store_true",
        help="fail unless the generated GitHub Pages 404.html is present",
    )
    args = parser.parse_args(argv[1:])

    errors = validate(args.dist, require_404=args.require_404)
    if errors:
        print("Publication validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    entrypoint_summary = "index.html"
    if (args.dist / "404.html").is_file():
        entrypoint_summary += " and 404.html"
    elif not args.require_404:
        entrypoint_summary += " (404.html not requested)"

    print(
        "Publication validation passed: "
        f"{len(CHAPTER_IMAGES)} chapter images, PDF, DOCX, {entrypoint_summary}, "
        f"and direct-path assets under {BASE_PATH}."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
