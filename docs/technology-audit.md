# Technology audit and update plan

Audit date: 2026-09-18 (America/Chicago). Release checks also ran on 2026-09-19 UTC.
Baseline: `cbb225d9980d49ebc01129120a9b16a368447c6f`, matched local HEAD and GitHub main at inspection.

## Decision and scope

Identify the technologies this repository actually executes or stores, verify current stable releases, and keep supported tooling current through tested updates. The September 18 baseline was a publication archive with executable maintenance and bundled skill helpers. Main subsequently added a Vite/React web edition; the September 20 reconciliation below extends that baseline.

The initial checkout was clean. The tracked-file audit included hidden directories, code imports, all seven package manifests, workflows, the DOCX ZIP/XML metadata, the PDF header and producer metadata, and all eight PNG headers. Before this change there were 25 Python files, 17 ECMAScript modules, two CommonJS files, 212 Markdown files, 95 JSON files, 38 YAML files, three templates, one text file, three extensionless files, and ten publication/image artifacts. All Python imports were standard-library imports; JavaScript helpers use Node built-ins and relative modules. The seven private npm packages are version 0.1.0 and declare no external dependencies or lockfiles.

The previous README incorrectly excluded JavaScript, Node.js and npm. The previous checker compared only Python feature versions, skipped Git, and treated lookup failures like upgrade alerts. This change adds full stable-version comparisons, explicit errors, actual runtime-pin proposals, and compatibility checks.

## Complete inventory and stable-release snapshot

The **current** column records the original observation or labels additions made by this change. It is not silently rewritten when an upstream release changes. **Latest** means the stable release observed from the linked official publisher, not a claim that it is installed. Machine versions stay separate from repository pins. The machine-readable inventory is [technology-versions.json](technology-versions.json).

| Technology | In-place version / evidence | Latest stable or applicable standard |
| --- | --- | --- |
| Git | 2.55.0 (local Git core) | [2.55.0](https://git-scm.com/) |
| Git for Windows | 2.55.0.windows.5 | [2.55.0.windows.5](https://github.com/git-for-windows/git/releases/latest) |
| Python | Default 3.14.0rc1; stable installs 3.13.14 and 3.12.10; prior CI selector 3.x | [3.14.7](https://www.python.org/downloads/) |
| Node.js LTS | 24.11.1 local; no prior repository pin | [24.21.0](https://nodejs.org/en/download/) |
| Node.js Current | Not selected for routine execution | [26.9.0](https://nodejs.org/en/download/) |
| npm | 11.6.2 local; seven dependency-free package.json files, version 0.1.0 | [12.0.2](https://registry.npmjs.org/npm/latest) |
| GitHub CLI | 2.96.0 local; hosted runner version is not pinned | [2.101.0](https://github.com/cli/cli/releases/latest) |
| WeasyPrint | 65.1 recorded in committed PDF | [70.0](https://github.com/Kozea/WeasyPrint/releases/latest) |
| actions/checkout | v7 major selector before audit; now SHA pinned, v7.0.1 | [7.0.1](https://github.com/actions/checkout/releases/latest) |
| actions/setup-python | v7 major selector before audit; now SHA pinned, v7.0.0 | [7.0.0](https://github.com/actions/setup-python/releases/latest) |
| actions/setup-node | SHA pinned, v7.0.0 | [7.0.0](https://github.com/actions/setup-node/releases/latest) |
| actions/upload-artifact | SHA pinned, v7.0.1 | [7.0.1](https://github.com/actions/upload-artifact/releases/latest) |
| peter-evans/create-pull-request | SHA pinned, v8.1.1 | [8.1.1](https://github.com/peter-evans/create-pull-request/releases/latest) |
| JavaScript / ECMAScript | ES modules and CommonJS; no language target pin | [ECMAScript 2026, ECMA-262 edition 17](https://ecma-international.org/publications-and-standards/standards/ecma-262/) |
| GitHub Actions / Dependabot | One maintenance workflow and weekly github-actions updater before audit | [Vendor-managed service; no installable version](https://docs.github.com/en/code-security/how-tos/secure-your-supply-chain/secure-your-dependencies/auto-update-actions) |
| Hosted runner OS and Bash | ubuntu-latest prior workflow; new CI uses ubuntu-latest and windows-latest; exact image and shell logged per run | [GitHub-managed image; Bash stable series 5.3](https://github.com/actions/runner-images) |
| Markdown | No parser or formal conformance version pinned | [CommonMark 0.31.2; GFM 0.29-gfm](https://spec.commonmark.org/0.31.2/) |
| YAML | No dialect declaration; custom minimal parser in a bundled skill | [1.2.2](https://yaml.org/spec/1.2.2/) |
| JSON | Native Python/Node parsers; no independent dependency version | [RFC 8259](https://www.rfc-editor.org/rfc/rfc8259) |
| JSON Schema | Draft-07 declaration | [2020-12](https://json-schema.org/specification) |
| DOCX / OOXML | 2006 WordprocessingML namespace; exact ECMA edition not established | [ECMA-376 edition 5, parts dated 2015/2016/2021](https://ecma-international.org/publications-and-standards/standards/ecma-376/) |
| PDF | 1.7; 26 pages | [2.0, ISO 32000-2:2020](https://www.iso.org/standard/75839.html) |
| PNG | Eight 1200 x 627, 8-bit RGB/RGBA; specification edition not encoded | [W3C third edition, 2025](https://www.w3.org/TR/png/) |
| XML | 1.0 declaration | [XML 1.0 fifth edition (1.1 is a separate branch)](https://www.w3.org/TR/xml/) |
| ZIP | ZIP extraction version 2.0 / deflate (package metadata) | [APPNOTE 6.3.10](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT) |
| Document authoring metadata | DOCX: Microsoft Word 12.0.0 / AppVersion 12.0000; PDF Creator: ChatGPT | [Not an installed-software version claim](https://ecma-international.org/publications-and-standards/standards/ecma-376/) |

The new repository pins are Python **3.14.7** and Node LTS **24.21.0**. These select CI runtimes; they do not install software on this workstation. Node Current **26.9.0** is monitored separately. npm **12.0.2** is newer than the bundled npm **11.19.0** in the selected Node LTS release; no independent npm upgrade is needed for these dependency-free tests.

### Technologies named in the request that are not runtime dependencies

- At the September 18 baseline, TypeScript, Vite, Tailwind CSS, React, and Next.js appeared only in guidance. The September 20 main now declares TypeScript, Vite, Tailwind CSS, and React in the root application; Next.js remains absent.
- Mermaid: a fenced example in a thread-extraction test fixture. No Mermaid renderer, CLI or version pin is present.
- Replit, Notion, ChatGPT, VS Code, browsers and Explorer: tools or external services, not declared solution dependencies. Selecting them in a task does not make them part of this repository's runtime.
- Microsoft Word 12.0.0 in DOCX metadata is historical producer text, not evidence that Word 2007 is installed. PDF metadata names ChatGPT as Creator, not a model version.
- WeasyPrint's transitive libraries, fonts and native dependencies cannot be reconstructed reliably from the generated PDF. No generator environment or dependency lockfile was found.

### Source ledger

All version links in the inventory point to first-party specifications, release pages or distribution registries. Retrieved 2026-09-18 local / 2026-09-19 UTC. These publishers are authoritative for their releases; the links support the latest-version column, while local paths and command observations support the in-place column.

| Source title and publisher | Claim supported |
| --- | --- |
| [Downloads, Python Software Foundation](https://www.python.org/downloads/) | Stable 3.14.7; 3.15 remains prerelease |
| [Downloads and release index, Node.js](https://nodejs.org/en/download/) | Current 26.9.0; LTS 24.21.0; [machine-readable distribution index](https://nodejs.org/dist/index.json) also records bundled npm |
| [Latest registry release, npm](https://registry.npmjs.org/npm/latest) | npm 12.0.2 and its Node engine requirements |
| [Git, Git project](https://git-scm.com/) and [Git for Windows releases](https://github.com/git-for-windows/git/releases/latest) | Core 2.55.0; Windows revision 5 |
| [GitHub CLI releases, GitHub](https://github.com/cli/cli/releases/latest) | CLI 2.101.0 |
| [WeasyPrint v70.0, Kozea / CourtBouillon](https://github.com/Kozea/WeasyPrint/releases/tag/v70.0) | Current generator release; not proof of publication regeneration |
| [checkout](https://github.com/actions/checkout/releases/latest), [setup-python](https://github.com/actions/setup-python/releases/latest), [setup-node](https://github.com/actions/setup-node/releases/latest), [upload-artifact](https://github.com/actions/upload-artifact/releases/latest), GitHub Actions | 7.0.1, 7.0.0, 7.0.0, 7.0.1 respectively; release tag commit SHAs verified through GitHub |
| [Create Pull Request releases, Peter Evans](https://github.com/peter-evans/create-pull-request/releases/latest) | 8.1.1; [usage documentation](https://github.com/peter-evans/create-pull-request) describes required PR-creation permission |
| [ECMA-262](https://ecma-international.org/publications-and-standards/standards/ecma-262/) and [ECMA-376](https://ecma-international.org/publications-and-standards/standards/ecma-376/), Ecma International | ECMAScript 2026; OOXML fifth-edition parts |
| [PDF, ISO](https://www.iso.org/standard/75839.html), [PNG](https://www.w3.org/TR/png/) and [XML](https://www.w3.org/TR/xml/), W3C; [ZIP, PKWARE](https://pkware.cachefly.net/webdocs/casestudies/APPNOTE.TXT) | Current relevant document/container standards; no automatic conversion mandate |
| [CommonMark](https://spec.commonmark.org/0.31.2/), [GFM, GitHub](https://github.github.com/gfm/), [YAML project](https://yaml.org/spec/1.2.2/), [JSON, IETF](https://www.rfc-editor.org/rfc/rfc8259), [JSON Schema project](https://json-schema.org/specification) | Published syntax/schema revisions in the inventory |
| [GNU Bash manual](https://www.gnu.org/s/bash/manual/bash.html) and [GitHub runner images](https://github.com/actions/runner-images) | Bash stable series 5.3; actual distribution builds and image versions remain runner-managed |
| [Triggering workflows, GitHub](https://docs.github.com/en/actions/how-tos/write-workflows/choose-when-workflows-run/trigger-a-workflow) | Token-created PR workflows may need a maintainer to approve execution; do not assume automatic PR checks |

## Implemented update path

1. **Every Monday at 09:17 UTC**, or on manual dispatch, the release workflow queries 13 official feeds/checks. Manual runs default to report/patch mode on any branch; enable `propose_updates` on the default branch to create a PR. Python patch changes are included. Preview releases, malformed responses and apparent source downgrades fail visibly. A network failure cannot produce a partial update.
2. It prepares changes only to `docs/technology-versions.json`, `.python-version` and `.node-version`. A release-reference update is explicitly different from an installed-tool update. The original audit observations remain intact.
3. It installs candidate Python and Node LTS runtimes and runs the maintenance and bundled-helper checks. A test failure blocks PR creation.
4. It creates or refreshes **one** `codex/automated-technology-updates` pull request. There is no automatic approval or merge. Major Node changes follow the LTS channel; Python stable feature releases become test candidates automatically. Review breaking changes before merging.
5. A separate read-only PR workflow runs on Windows and Linux with the exact pins. A maintainer may need to approve workflow execution for token-created PRs. The scheduled job's Linux candidate tests already run before the proposal.
6. Dependabot checks the SHA-pinned Actions weekly, including major releases. Action version references in the audit may advance before a Dependabot PR is merged; the workflow SHA is the actual selected version.
7. Every run retains a report, hosted-tool version log and proposed patch for 30 days. Failed source checks remain failed. If GitHub blocks PR creation, the job fails explicitly and the patch remains downloadable.

### Activation and repository policy

The existing weekly workflow is active on GitHub. This revised workflow and its companion validation become the default-branch automation only after this change is merged.

At audit, the repository returned `default_workflow_permissions=read` and `can_approve_pull_request_reviews=false`. The proposed write job requests only contents and pull-request write permissions. An owner must enable **Settings > Actions > General > Allow GitHub Actions to create and approve pull requests** for the proposal action to work. This setting is not changed by the audit; the workflow itself never approves or merges anything. If the policy remains disabled, use the downloadable patch and create a normal reviewed PR. No PAT or new secret is required.

[Scheduled Actions](https://docs.github.com/en/actions/reference/workflows-and-actions/events-that-trigger-workflows#schedule) can be delayed and, for inactive public repositories, disabled by GitHub. Check the workflow status if expected weekly runs stop. This is a recurring maintenance mechanism, not a guarantee of immediate or unattended adoption.

### Explicit manual lanes

| Area | When and owner | Required update and validation |
| --- | --- | --- |
| Workstation Git, Python, Node, npm and gh | Repository owner when a release report flags a relevant gap | Use official installers/version managers, respect npm engine compatibility, rerun the maintenance checks, record observed versions in a new audit. CI does not mutate other machines. |
| WeasyPrint and publication generation | Editor/build owner when source is recovered or before republication | Recover the canonical manuscript and original generation recipe; create a locked generator environment; migrate 65.1 to the reviewed stable release; regenerate DOCX/PDF together; compare text, citations, metadata and every page. The current 26-page PDF and previously documented 28-page DOCX risk remain unresolved. |
| Standards, schema dialects and custom YAML parser | Repository owner quarterly, starting 2026-12-18, or on relevant artifact change | Recheck the linked specifications. Change only where compatibility requires it. Test fixtures before migrating Draft-07 to 2020-12. Do not convert valid static artifacts just because a specification has a newer edition. |
| Hosted OS, Bash and GitHub services | Maintainer on image migration announcements or CI failure | Inspect the recorded image/tool versions and upstream runner notes; verify both operating systems. GitHub supplies security/package updates. |
| Future third-party dependencies | Contributor adding a dependency | Add a manifest and lockfile, register the appropriate Dependabot ecosystem and directory, extend this inventory and validation. No package installation is needed today. |

### Local commands

Use a stable installed Python interpreter. On this machine `py -3.13` selects 3.13.14; bare `py` selects the older 3.14.0 release candidate.

```powershell
py -3.13 -X utf8 scripts/validate-maintenance.py
py -3.13 -X utf8 scripts/check-technology-versions.py
py -3.13 -X utf8 scripts/check-technology-versions.py --update
```

The online checker accepts `GH_TOKEN` or `GITHUB_TOKEN` for authenticated GitHub release access. Without authentication, shared-IP API limits may cause exit 2. It never sends that token to Python, Node, npm or Git websites. Exit 0 means no reference drift or updates prepared, 1 means a newer reference/pin is available in check-only mode, and 2 means incomplete verification.

## Validation and evidence boundaries

- **Confirmed:** all 13 live release checks succeeded using official feeds with authenticated GitHub access. The Python patch-release regression, LTS/current selection, prerelease rejection, no-downgrade behavior, token host restriction and no-write-on-failure paths have automated tests.
- **Confirmed locally:** seven Python test files and eight Node test files pass on Python 3.13.14 / Node 24.11.1. Seven JavaScript test suites needed current skill names, CRLF-tolerant frontmatter and file-URL imports to work on Windows. These were existing test defects, not claimed runtime upgrade regressions.
- **Explicit exception:** the frozen Foundry donor test assumes a second mirror at `.agents/.agents/skills/okhp3-skill-foundry`, which is absent. The runner skips exactly that optional mirror test when absent, retains the seven other integrity tests, and preserves the donor package's recorded hashes. This does not establish external mirror synchronization.
- **Confirmed in CI:** Python 3.14.7 / Node 24.21.0 passed on hosted Windows and Linux in [maintenance run 35420073911](https://github.com/OKHP3/3-years-with-chatgpt/actions/runs/35420073911). The [manual report-only release run 35420120788](https://github.com/OKHP3/3-years-with-chatgpt/actions/runs/35420120788) also passed live source checks, candidate tests and report/patch upload. PR creation was intentionally not exercised in that report-only run; the repository permission requirement remains unresolved.
- **Confirmed scope:** DOCX, PDF and all eight PNG assets are unchanged. No source content, artifact metadata, global tools, GitHub repository settings or other machines are modified by the update script.

## Claim and uncertainty register

| Claim | Tier | Evidence | Consequence if false | Next check |
| --- | --- | --- | --- | --- |
| The September 18 baseline had no web application stack | Historical | Baseline commit above; superseded by September 20 application inventory | Wrong upgrade scope | Check root manifests and application build |
| Python and Node are real helper runtimes | Confirmed | Executable scripts, imports and package test commands | Missing maintenance coverage | Run pinned-runtime CI |
| Latest release values are current at retrieval | Confirmed snapshot | Official sources above and live resolver output | Wrong candidate version | Weekly resolver and no-downgrade checks |
| Original publication is reproducible | Unknown | No manuscript/build recipe/lockfile found | Changed or irreproducible content | Recover source before regeneration |
| Replit matches local/GitHub tooling | Unknown | Connector returned reauthentication required | Unsupported cross-host parity claim | Reauthenticate and inspect the actual project |
| CI pins provide a sustainable update path | Proposal implemented, activation pending merge | Workflow, tests and bounded file updates | Stale runtimes or blocked proposals | Merge reviewed change, enable PR creation or use patches, then manually run the workflow |

Next action: review and merge the tested maintenance change, then run **Technology version check** on the default branch and verify its report and PR-creation policy.

## September 20 main reconciliation

Main added a static Vite/React web edition after the original audit. The root `package.json` and `package-lock.json` now establish application dependencies; their declared and locked versions are recorded in `applicationDependencies` in the JSON inventory. These are installed-source observations, not new upstream freshness claims. Dependabot monitors the root npm dependencies. The Windows/Linux validation workflow now installs the lockfile, checks TypeScript, builds the web edition, and validates publication output as well as the existing maintenance checks. The DOCX, PDF, and eight social images remain unchanged.

The frozen Foundry test package is staged byte-for-byte outside a directory named `workspace` before execution. This prevents its historical fixture exclusion from accidentally excluding the entire package when the checkout itself is under `/workspace`; the existing optional external-mirror exception remains explicit.
