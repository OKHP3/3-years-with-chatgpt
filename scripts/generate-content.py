#!/usr/bin/env python3
"""Generate the small, typed content manifest consumed by the static SPA."""

from __future__ import annotations

import json
import shutil
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
OUT = ROOT / "src" / "generated" / "content.json"
PUBLIC_IMAGES = ROOT / "public" / "assets" / "social-series"

CHAPTERS = [
    ("01", "The spark", "A public release that changed the rhythm of work."),
    ("02", "Under the hood", "Transformers, prediction, and the shape of language."),
    ("03", "The model race", "From proof of concept to a new computing layer."),
    ("04", "Why it matters", "Capability moved from novelty into everyday practice."),
    ("05", "The field expands", "GPTs, Gemini Gems, and Copilot take different paths."),
    ("06", "Tools with purpose", "Custom AI becomes specific, useful, and personal."),
    ("07", "The reality check", "Hallucination, bias, governance, and human judgment."),
    ("08", "What comes next", "The future unfolds one prompt, and one choice, at a time."),
]


def main() -> None:
    items = [
        {
            "number": number,
            "title": title,
            "summary": summary,
            "image": f"/assets/social-series/3-years-with-chatgpt-part{number}.png",
        }
        for number, title, summary in CHAPTERS
    ]
    OUT.parent.mkdir(parents=True, exist_ok=True)
    OUT.write_text(json.dumps({"chapters": items}, indent=2) + "\n", encoding="utf-8")
    PUBLIC_IMAGES.mkdir(parents=True, exist_ok=True)
    for image in (ROOT / "assets" / "social-series").glob("*.png"):
        shutil.copy2(image, PUBLIC_IMAGES / image.name)
    print(f"Generated {OUT.relative_to(ROOT)} and staged {len(items)} publication images")


if __name__ == "__main__":
    main()