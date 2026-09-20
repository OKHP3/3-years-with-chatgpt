# 3-years-with-chatgpt

Publication artifacts and the interactive web edition of the *3 Years with ChatGPT* series, with maintenance automation and bundled agent-skill helpers.

## Web edition

The static SPA uses Vite, React, TypeScript, and Tailwind CSS. A dependency-free Python script generates its content manifest before development and production builds.

```bash
npm install
npm run dev
```

Production builds use `npm run build` and output to `dist/`. The bundle uses `/3-years-with-chatgpt/` as its production base path. CI builds and validates it, but this repository does not currently configure a Pages deployment workflow or an active GitHub Pages site.

## Technology inventory

The [technology audit and update plan](docs/technology-audit.md) records every observed technology, in-place versions, official stable-release sources, scope exclusions and remaining unknowns. [technology-versions.json](docs/technology-versions.json) is the machine-readable inventory.

The publication uses DOCX/OOXML, PDF and PNG. Maintenance and bundled helpers use Python and JavaScript/Node.js, with Markdown, YAML, JSON and JSON Schema for guidance and data. Seven private npm packages contain test commands but have no third-party dependencies. The web edition uses TypeScript, Vite, Tailwind CSS, and React, declared in the root package manifest and lockfile. Mermaid appears only in a bundled helper test fixture.

## Updates and validation

The [weekly technology check](.github/workflows/technology-version-check.yml) compares official stable releases and prepares tested Python/Node LTS pin updates. It opens one review PR when repository policy permits and always saves a report and patch. [Dependabot](.github/dependabot.yml) updates GitHub Actions and the root npm application dependencies weekly. [Maintenance validation](.github/workflows/maintenance-validation.yml) tests the selected runtimes on Windows and Linux.

Run `python -X utf8 scripts/validate-maintenance.py` for offline checks, or `python scripts/check-technology-versions.py` for live release checks. Add `--update` to prepare local runtime-pin and release-reference changes. See the audit for Windows commands, the explicit optional-mirror test exception and PR-creation activation requirements.

Publication regeneration, workstation upgrades and format/schema migrations require the separate review steps in the audit. The workflow does not change the essay or install tools on other computers.

## Repository layout

- `docs/publication/`: paired DOCX and PDF outputs.
- `assets/social-series/`: eight ordered 1200 x 627 companion images.
- `src/`, `index.html`, and `vite.config.ts`: the static web edition.
- `scripts/` and `tests/`: maintenance utilities and regression tests.
- `.python-version` and `.node-version`: exact CI runtime selections.
- `.agents/skills/`: bundled agent skills and executable helpers.
