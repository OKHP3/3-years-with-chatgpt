# 3-years-with-chatgpt

## Project identity

- Suite: OverKill Hill / Writings
- Repository: https://github.com/OKHP3/3-years-with-chatgpt
- Root: this directory is the single Git repository root.
- Type: static long-form writing, publication artifacts, and a Vite/React web edition.
- Current status: publication artifacts are present and renderable. Editorial work appears paused while repository maintenance continues; publication status and revision status are unknown.
- Related repositories: none identified locally or in repository metadata.

## What this project is

### Confirmed by repository evidence

The repository contains a long-form AI explainer package. The visible title in the publication is:

> GPTs Unplugged: The Wild Ride of AI Chatbots (and How OverKill Hill Is Pushing the Limits)

The essay explains GPTs and their evolution, compares OpenAI GPTs with Google Gemini Gems and Microsoft Copilot Studio, discusses AI limitations and governance, and presents OverKill Hill P3 tools including Gleefully Tools, BFS, BrandGuard, Foundry, Ask Jamie, HomeEstimate-R, and Unnocked Truth.

The package includes an editable DOCX, a PDF publication, and eight 1200 x 627 PNG assets that appear intended for a social or LinkedIn series.

### Inferred

The likely user value is a shareable, public-facing explanation of generative AI that also introduces OverKill Hill P3's AI work to general readers. The repository name and filenames suggest a three-year ChatGPT retrospective or LinkedIn series, but the current publication text is an AI history and product comparison essay rather than a clearly documented personal retrospective.

### Unknown

- The canonical project title and intended editorial scope.
- The intended audience and publication channel beyond the artifact names and essay references.
- Whether the PDF, DOCX, or an untracked external source is the canonical manuscript.
- Whether the project is active, archived, or awaiting revision.
- Any longer-term vision or roadmap.

## Scope and boundaries

This repository contains publication artifacts and a static web edition in `src/`. Vite builds the React/TypeScript/Tailwind application; a Python script generates its content manifest. There is no server-side API or data store.

In scope:

- The essay manuscript, publication exports, and static web edition.
- The eight numbered PNG assets.
- Project-level writing guidance and the embedded agent skills under `.agents/skills/`.
- Editorial, citation, metadata, and rendering checks for these artifacts.

Out of scope unless explicitly requested:

- Building or deploying the external AI tools described in the essay.
- Reconstructing missing source documents referenced by `file://` citations.
- Inventing a publication status, source-of-truth workflow, or roadmap.
- Broad rewrites of the essay when the requested change is only project guidance.

## Repository structure

- `README.md`: short project overview and technology inventory; it is not a manuscript or editorial brief.
- `docs/publication/linkedin-series-3-years-with-chatgpt.docx`: editable Word document. It has 197 non-empty paragraphs, no tables, no inline images, no tracked changes, and no comments.
- `docs/publication/linkedin-series-3-years-with-chatgpt.pdf`: 26-page letter-size PDF produced with WeasyPrint 65.1. Its PDF metadata title is `LinkedIn Series: 3 Years with ChatGPT`, which differs from the visible essay title.
- `assets/social-series/3-years-with-chatgpt-part01.png` through `part08.png`: eight RGB/RGBA social-format images, each 1200 x 627 pixels.
- `docs/technology-versions.json`: audited technology inventory and release baselines.
- `docs/technology-audit.md`: source-backed version comparison, update policy, activation requirements and evidence boundaries.
- `scripts/check-technology-versions.py`: dependency-free release drift checker.
- `scripts/validate-maintenance.py` and `tests/`: maintenance and bundled-helper validation.
- `.python-version` and `.node-version`: exact CI runtime pins.
- `.github/workflows/technology-version-check.yml`: weekly release checks and tested update proposals.
- `.github/workflows/maintenance-validation.yml`: Windows/Linux validation of selected runtimes.
- `.github/dependabot.yml`: weekly GitHub Actions update configuration.
- `.agents/skills/`: embedded, project-local skill packages, including discovery, Notion routing, skill cataloging, skill authoring, and thread-context extraction guidance.
- `CLAUDE.md`: Claude-specific entry point that delegates to this file.
- `.gitignore`: ignores generated Python caches and macOS metadata; those are not publication artifacts.

The root `package.json`, lockfile, `src/`, Vite configuration, define the web edition. The production base path targets `/3-years-with-chatgpt/`; no Pages deployment workflow is configured. No nested repositories or submodules were found. Seven bundled skills have private `package.json` files with Node test commands and no third-party dependencies. Other skills also contain Python and CommonJS helpers and tests. These are supporting capabilities, not a web application.

## Technology and workflow

The project uses Git and static document formats: Markdown, DOCX/OOXML, PDF and PNG. Python and JavaScript/Node.js run maintenance and skill helpers; YAML, JSON and JSON Schema describe configuration and fixtures. The web edition uses React, TypeScript, Vite, and Tailwind CSS, installed with `npm ci` from the root lockfile. GitHub Actions checks stable releases and proposes tested Python/Node LTS pin updates; Dependabot handles Action references and root npm dependencies. The audit documents manual publication and workstation update lanes.

The observable publication flow is inferred to be:

1. An external or missing manuscript source is edited or generated.
2. A DOCX and PDF are produced as publication artifacts.
3. Eight numbered PNGs are maintained as companion or promotional assets.

The essay describes external web sites, custom GPTs, and Ko-fi; those mentions do not establish implemented integrations. The Vite production base path is a build setting, not proof that this web edition has been deployed.

## Local skills

Use a skill's own `SKILL.md` when the task matches that skill. The embedded skills are supporting capabilities, not the project runtime.

The skill cataloger can regenerate a skills inventory when explicitly requested. Do not run it during ordinary essay work because it creates or updates generated catalog files outside the scope of a guidance-only change.

## Conventions for changes

- Do not use em dashes in newly generated content.
- Preserve standalone punchy lines when editing the essay. Do not consolidate them into paragraphs without an explicit request.
- Apply the ROY principle: explanation and verbosity should earn their space.
- Preserve the existing artifact filenames and `part01` through `part08` ordering unless the owner requests a packaging change.
- Treat the DOCX and PDF as paired publication outputs. If manuscript content changes, identify the real source of truth first and regenerate or update both outputs deliberately.
- Do not claim that an external tool, integration, or deployment exists based only on prose in the essay.
- Do not add credentials, private URLs, or sensitive personal information to this guide or to public artifacts.
- The inherited AutoCAD R10 rule is not relevant to the current artifacts. If AutoCAD material is later added, R10 remains the required version.
- Branch strategy and commit-message conventions are not documented. Do not invent a repository-specific branching policy.

## Validation

Run `python -X utf8 scripts/validate-maintenance.py` for maintenance regression tests and bundled helper tests. CI runs this with the pinned Python and Node versions on Windows and Linux. The runner explicitly skips one optional Foundry promotion-mirror test when that external mirror is absent, preserving its frozen package hashes. For the web edition, run `npm ci`, `npm run check`, `npm run build`, and `npm run check:publication`. CI validates the application build; publication is not configured by these checks.

For document changes, use these checks as applicable:

```bash
git status --short
pdfinfo docs/publication/linkedin-series-3-years-with-chatgpt.pdf
mkdir -p tmp/pdfs
pdftoppm -png docs/publication/linkedin-series-3-years-with-chatgpt.pdf tmp/pdfs/page
python3 scripts/check-technology-versions.py
```

For DOCX review, use the local Documents skill's `render_docx.py` renderer and inspect the resulting page PNGs. The current DOCX rendered successfully to 28 pages in the local environment, while the committed PDF contains 26 pages. That difference is a known parity risk and should be checked after any content or layout change.

For image changes, verify that all eight assets remain present, ordered, and 1200 x 627 pixels. For guidance-only changes, re-read every changed guidance file and confirm that no project artifact was modified.

## Safe change procedure

1. Check `git status --short` and preserve any existing user changes.
2. Determine whether the request concerns guidance, manuscript content, publication layout, or promotional assets.
3. For manuscript work, identify the missing or external source of truth before editing the DOCX or PDF directly.
4. Make the smallest scoped change. Change dependencies or CI only when the request authorizes that maintenance; keep secrets and unrelated artifacts unchanged.
5. Render and inspect both document formats when either publication artifact changes.
6. Recheck filenames, image dimensions, citations, metadata, and page transitions before handoff.

## Known gaps and risks

- The repository name, filenames, PDF metadata, and visible essay title do not agree.
- Publication outputs and social images are nested under `docs/publication/` and `assets/social-series/` to keep the repository root limited to authority files and required tooling anchors.
- `README.md` is only a short project and technology overview; it does not define the canonical manuscript, editorial scope, or publication workflow.
- No canonical editable source is present in the repository.
- The PDF and DOCX have different rendered page counts.
- The essay contains `file://` references to source PDFs that are not present here, so those citations cannot be validated locally.
- The essay includes time-sensitive product and platform claims. Fact-check them before republication.
- Generated Python bytecode, raw skill-evaluation workspaces, and a duplicate skill-promotion mirror were removed during the August 2026 repository cleanup; the reusable skill packages remain under `.agents/skills/`.

## Keeping this file current

Update this guide when the canonical title, source format, artifact set, publication workflow, or validation commands change. Keep confirmed facts, inferences, and unknowns labeled so future agents do not turn repository names or essay claims into unsupported project facts.

Technology and maintenance sections verified: 2026-09-18. Earlier publication rendering observations were not rerun because the artifacts were unchanged.

## Imported Claude Cowork project instructions
