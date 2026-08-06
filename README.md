# 3-years-with-chatgpt

This repository contains the publication artifacts for the *3 Years with ChatGPT* series. It is a static document archive, not a TypeScript, Vite, Tailwind, React, or JavaScript application.

## Technology inventory

The audited technology inventory, including current evidence and stable-release references, is maintained in [docs/technology-versions.json](docs/technology-versions.json). The repository currently uses Git, Python helper scripts, WeasyPrint for the documented PDF export, DOCX/OOXML, PDF, PNG, Markdown, and GitHub Actions for maintenance automation. No package manifest or lockfile is present, so TypeScript, JavaScript, Vite, Tailwind, React, Node.js, and npm are not used by this solution.

The scheduled [technology version check](.github/workflows/technology-version-check.yml) checks stable Python and WeasyPrint releases weekly. It opens or updates a GitHub issue when the recorded stable version changes. Dependabot tracks the GitHub Actions used by that workflow. A human should review the release notes and regenerate publication artifacts where appropriate; the workflow does not silently rewrite DOCX or PDF files.

## Repository layout

- `docs/publication/`: paired DOCX and PDF publication outputs.
- `assets/social-series/`: the eight ordered 1200 x 627 companion images.
- `scripts/`: dependency-free maintenance utilities.
- `.agents/`: project-local agent skills and their catalog.
