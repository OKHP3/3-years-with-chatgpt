#!/usr/bin/env python3
"""Validate the static publication files emitted by a production build."""

from __future__ import annotations

import re
import sys
from pathlib import Path


BASE_PATH = "/3-years-with-chatgpt/"
CHAPTER_IMAGES = tuple(
    f"assets/social-series/3-years-with-chatgpt-part{number:02d}.png"
    for number in range(1, 9)
)


def validate(dist: Path) -> list[str]:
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

    index = dist / "index.html"
    if not index.is_file():
        errors.append("Missing production entrypoint: index.html")
        return errors

    html = index.read_text(encoding="utf-8")
    if BASE_PATH not in html:
        errors.append(
            f"Production entrypoint does not use the GitHub Pages base path: {BASE_PATH}"
        )

    # Vite puts the production base in the JS bundle used to construct the
    # chapter image URLs. Checking the bundle catches a base-path regression
    # even when the entrypoint itself still contains a prefixed asset URL.
    bundles = sorted((dist / "assets").glob("*.js"))
    bundle_text = "\n".join(
        bundle.read_text(encoding="utf-8") for bundle in bundles
    )
    if BASE_PATH.rstrip("/") not in bundle_text:
        errors.append(
            f"Production JavaScript does not use the GitHub Pages base path: {BASE_PATH}"
        )

    # Root-relative HTML assets bypass GitHub Pages' project subpath.
    root_relative_assets = re.findall(
        r"""(?:src|href)=["'](/(?:assets|[^/]+/)?[^"']+)["']""",
        html,
    )
    unprefixed_assets = [
        asset for asset in root_relative_assets if not asset.startswith(BASE_PATH)
    ]
    if unprefixed_assets:
        errors.append(
            "Production entrypoint contains unprefixed URLs: "
            + ", ".join(sorted(set(unprefixed_assets)))
        )

    return errors


def main(argv: list[str]) -> int:
    dist = Path(argv[1]) if len(argv) > 1 else Path("dist")
    errors = validate(dist)
    if errors:
        print("Publication validation failed:")
        for error in errors:
            print(f"- {error}")
        return 1

    print(
        "Publication validation passed: "
        f"{len(CHAPTER_IMAGES)} chapter images, PDF, DOCX, and {BASE_PATH} URLs."
    )
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))