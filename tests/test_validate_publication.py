from __future__ import annotations

import subprocess
import sys
import tempfile
import unittest
from pathlib import Path


PROJECT_ROOT = Path(__file__).resolve().parents[1]
VALIDATOR = PROJECT_ROOT / "scripts" / "validate-publication.py"
BASE_PATH = "/3-years-with-chatgpt/"
CHAPTER_IMAGES = tuple(
    f"assets/social-series/3-years-with-chatgpt-part{number:02d}.png"
    for number in range(1, 9)
)


class PublicationValidatorTests(unittest.TestCase):
    def setUp(self) -> None:
        self.temp_dir = tempfile.TemporaryDirectory()
        self.addCleanup(self.temp_dir.cleanup)
        self.dist = Path(self.temp_dir.name) / "dist"
        self.create_valid_publication()

    def create_valid_publication(self) -> None:
        for image in CHAPTER_IMAGES:
            image_path = self.dist / image
            image_path.parent.mkdir(parents=True, exist_ok=True)
            image_path.write_bytes(b"chapter image fixture")

        downloads = self.dist / "downloads"
        downloads.mkdir(parents=True, exist_ok=True)
        (downloads / "publication.pdf").write_bytes(b"PDF fixture")
        (downloads / "publication.docx").write_bytes(b"DOCX fixture")

        assets = self.dist / "assets"
        assets.mkdir(parents=True, exist_ok=True)
        (assets / "app.js").write_text(
            f'const publicationBase = "{BASE_PATH.rstrip("/")}";',
            encoding="utf-8",
        )
        (assets / "app.css").write_text("/* CSS fixture */", encoding="utf-8")

        (self.dist / "index.html").write_text(
            "<!doctype html>\n"
            "<html><head>\n"
            f'<base href="{BASE_PATH}" />\n'
            f'<script type="module" src="{BASE_PATH}assets/app.js"></script>\n'
            f'<link rel="stylesheet" href="{BASE_PATH}assets/app.css" />\n'
            "</head><body><div id=\"root\"></div></body></html>\n",
            encoding="utf-8",
        )

    def run_validator(self, *arguments: str) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(VALIDATOR), str(self.dist), *arguments],
            cwd=PROJECT_ROOT,
            check=False,
            capture_output=True,
            text=True,
        )

    def assert_validation_fails_with(self, diagnostic: str) -> str:
        result = self.run_validator()
        output = result.stdout + result.stderr
        self.assertNotEqual(0, result.returncode, output)
        self.assertIn(diagnostic, output)
        return output

    def test_valid_publication_passes(self) -> None:
        result = self.run_validator()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Publication validation passed:", result.stdout)
        self.assertIn("404.html not requested", result.stdout)

    def test_missing_chapter_image_fails_with_its_path(self) -> None:
        missing_image = CHAPTER_IMAGES[3]
        (self.dist / missing_image).unlink()

        output = self.assert_validation_fails_with("Missing chapter images:")
        self.assertIn(missing_image, output)

    def test_missing_pdf_fails_with_download_diagnostic(self) -> None:
        (self.dist / "downloads" / "publication.pdf").unlink()

        self.assert_validation_fails_with("Missing publication download: *.pdf")

    def test_missing_docx_fails_with_download_diagnostic(self) -> None:
        (self.dist / "downloads" / "publication.docx").unlink()

        self.assert_validation_fails_with("Missing publication download: *.docx")

    def test_incorrect_pages_base_path_fails_with_expected_base(self) -> None:
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                f'<base href="{BASE_PATH}" />',
                '<base href="/incorrect-base/" />',
                1,
            ),
            encoding="utf-8",
        )

        self.assert_validation_fails_with(
            f"index.html must set its base URL to {BASE_PATH}"
        )

    def test_missing_base_element_fails(self) -> None:
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                f'<base href="{BASE_PATH}" />', "", 1
            ),
            encoding="utf-8",
        )
        self.assert_validation_fails_with(
            f"index.html must set its base URL to {BASE_PATH}"
        )

    def test_unprefixed_root_resource_fails(self) -> None:
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                f'{BASE_PATH}assets/app.css', '/assets/app.css', 1
            ),
            encoding="utf-8",
        )
        self.assert_validation_fails_with("unprefixed root URL: /assets/app.css")

    def test_missing_referenced_asset_fails(self) -> None:
        (self.dist / "assets" / "app.css").unlink()
        self.assert_validation_fails_with(
            f"references a missing Pages asset: {BASE_PATH}assets/app.css"
        )

    def test_missing_javascript_bundle_fails(self) -> None:
        (self.dist / "assets" / "app.js").unlink()
        self.assert_validation_fails_with(
            "Missing production JavaScript bundle: assets/*.js"
        )

    def test_relative_resources_resolve_from_the_publication_base(self) -> None:
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                f'{BASE_PATH}assets/', 'assets/'
            ),
            encoding="utf-8",
        )
        result = self.run_validator()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_external_and_data_urls_are_not_local_assets(self) -> None:
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                "</head>",
                '<link href="https://example.invalid/external.css" />'
                '<script src="//example.invalid/external.js"></script>'
                '<link href="data:text/css,body%7Bcolor:red%7D" />'
                '<a href="#section">Section</a></head>',
                1,
            ),
            encoding="utf-8",
        )
        result = self.run_validator()
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)

    def test_404_is_required_only_when_requested(self) -> None:
        result = self.run_validator("--require-404")
        self.assertNotEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("Missing GitHub Pages fallback entrypoint: 404.html", result.stdout)

    def test_matching_404_passes_when_requested(self) -> None:
        (self.dist / "404.html").write_bytes((self.dist / "index.html").read_bytes())
        result = self.run_validator("--require-404")
        self.assertEqual(0, result.returncode, result.stdout + result.stderr)
        self.assertIn("index.html and 404.html", result.stdout)

    def test_unequal_optional_404_fails(self) -> None:
        (self.dist / "404.html").write_text(
            (self.dist / "index.html").read_text(encoding="utf-8") + "<!-- altered -->",
            encoding="utf-8",
        )
        self.assert_validation_fails_with("404.html must be an exact copy of index.html")

    def test_404_with_different_resources_fails(self) -> None:
        (self.dist / "assets" / "other.css").write_text("/* Other CSS */", encoding="utf-8")
        (self.dist / "404.html").write_text(
            (self.dist / "index.html").read_text(encoding="utf-8").replace(
                "assets/app.css", "assets/other.css", 1
            ),
            encoding="utf-8",
        )
        self.assert_validation_fails_with("404.html does not reference the same local assets")

    def test_encoded_traversal_cannot_use_a_file_outside_dist(self) -> None:
        outside = self.dist.parent / "outside.js"
        outside.write_text("/* Outside publication directory */", encoding="utf-8")
        index = self.dist / "index.html"
        index.write_text(
            index.read_text(encoding="utf-8").replace(
                f'{BASE_PATH}assets/app.js', f'{BASE_PATH}%2e%2e/outside.js', 1
            ),
            encoding="utf-8",
        )
        self.assert_validation_fails_with("resource escapes the publication directory")


if __name__ == "__main__":
    unittest.main()
