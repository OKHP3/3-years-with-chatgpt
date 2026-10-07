# 3-years-with-chatgpt

This repository contains the publication artifacts and interactive web edition of the *3 Years with ChatGPT* series.

## Web edition

The static SPA uses Vite, React, TypeScript, and Tailwind CSS. A dependency-free Python script generates its content manifest before development and production builds.

```bash
npm install
npm run dev
```

Production builds use `npm run build` and output to `dist/`. The included GitHub Actions workflow deploys that bundle to GitHub Pages under `/3-years-with-chatgpt/`.

## Technology inventory

The audited publication technology inventory, including current evidence and stable-release references, is maintained in [docs/technology-versions.json](docs/technology-versions.json). Publication assets use Python helper scripts, WeasyPrint, DOCX/OOXML, PDF, PNG, Markdown, and GitHub Actions. The interactive edition adds Node.js, TypeScript, Vite, React, and Tailwind CSS.

The scheduled [technology version check](.github/workflows/technology-version-check.yml) checks stable Python and WeasyPrint releases, the latest Node.js LTS, and the core web-edition package releases weekly. It opens or updates a GitHub issue when a recorded stable version changes. Dependabot tracks the GitHub Actions used by that workflow. A human must review compatibility before changing publication-generation tooling; the workflow does not regenerate or rewrite DOCX or PDF files.

## Repository layout

- `docs/publication/`: paired DOCX and PDF publication outputs.
- `assets/social-series/`: the eight ordered 1200 x 627 companion images.
- `scripts/`: dependency-free maintenance utilities.
- `.agents/`: project-local agent skills and their catalog.
