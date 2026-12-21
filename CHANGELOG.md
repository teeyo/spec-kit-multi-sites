# Changelog

All notable changes to this project will be documented in this file.

The format follows [Keep a Changelog](https://keepachangelog.com/en/1.0.0/), and this project adheres to [Semantic Versioning](https://semver.org/spec/v2.0.0.html).

## [3.0.0] — 2026-12-21

### Added

- Add `/speckit.multi-sites.planning-mode` to switch project-wide Plan and Tasks detail without rerunning setup.
- Offer the native project-wide Spec Kit constitution command during setup when no established constitution exists.
- Offer an optional requirements-quality Checklist after planning, and an optional Converge review after implementation. Convergence can append remaining tasks and return to implementation; completed features can also be selected for review.
- Track the `checklist`, `implemented`, and `converge` stages so the new workflow can be paused and resumed.
- Configure compact Multi-Sites or complete native Spec Kit planning and task generation in setup; existing projects default to the compact mode.
- Populate new specifications from the feature request, ask focused clarification questions, and create an evaluated specification-quality checklist.

### Changed

- Apply established project constitution principles during planning and implementation, and ask before implementing when requirements checklists contain unchecked items.
- Sync Spec Kit's `.specify/feature.json` when creating or selecting a Multi-Sites feature, so native commands can locate the selected feature.
- Use site-qualified suggested branch names and per-target prefix detection. Legacy unqualified remote branches are not included in per-site numbering.
- Load only the selected continuation phase, support an optional direct-to-plan path for clean specs, and preserve explicit implementation progress across interruptions.
- Coordinate Multi-Sites runs with a per-project lock, and validate feature state and existing task files before updating them.
- **Breaking:** simplified the per-feature entry in the shared config's `features:` list down to `id`, `dir`, and `stage` only. `target` is no longer stored — it's derived from `dir`'s path whenever needed. `branch` and the `created`/`updated` timestamps are dropped entirely: the branch name is only a one-time suggestion shown when a spec is created, and `continue` now lists in-progress features ordered by the numeric prefix in `id` instead of by last-updated time.
- Legacy 2.x feature entries are migrated automatically under the workflow lock. Entries with `dir` keep it as authoritative; entries that only contain `target` derive `dir` from the project's `sites_folder` and `spec_mode`; malformed or duplicate identities stop migration instead of silently losing data.

### Fixed

- Removed leftover "update the timestamp" instructions from every phase file and from `specify`/`continue`, left over from before `created`/`updated` were dropped from the feature schema.
- `specify` no longer asks which target to use when `core` is the only option (no site sub-folders exist yet) — a single-option prompt would be rejected; it now selects `core` directly.
- `continue` no longer asks which feature to resume when there is exactly one in-progress feature and no completed ones to offer for review — it now auto-selects the only candidate instead of sending the question tool a single-option prompt.

## [2.1.0] — 2026-07-09

### Added

- New optional **Analyze** phase in `/speckit.multi-sites.continue`, inserted between Tasks and Implement. After Tasks completes, the user can choose to run Analyze (cross-checks `spec.md`, `plan.md`, and `tasks.md` for uncovered requirements, orphan tasks, contradictions, and missing file changes, then lets the user resolve any findings) before Implement, or skip straight to Implement as before.
- `analyze` added as a valid `stage` value in the shared config's `features:` tracker.

### Changed

- Resuming a feature whose `stage` is still `tasks` now checks whether any tasks are already checked off: if implementation was already started and paused partway, `continue` resumes Implement directly instead of re-asking Analyze vs. Implement.
- Updated installation instructions to install from a GitHub release/branch zip archive (auto-resolved latest release, `main` branch zip, or a pinned release tag) instead of cloning the bare repository URL.

## [2.0.0] — 2026-07-01

### Added

- `features:` list in the shared config file (`.specify/extensions/multi-sites/multi-sites-config.yml`) — a single, centralized tracker for every spec's `id`, `target`, `dir`, `branch`, and current workflow `stage` (`specify` | `clarify` | `plan` | `tasks` | `done`), with `created`/`updated` timestamps (date + time). Only the feature's directory is stored — `spec.md`, `plan.md`, and `tasks.md` are standard filenames within it, and the spec organisation mode is a global, project-level setting rather than being repeated per feature.
- Spec number prefix detection from both git remote branches and local folders.
- Manual verification step for the auto-incremented prefix number.

### Changed

- **Breaking:** renamed the extension from `spec-kit-multi-sites` to `multi-sites`. Command namespace changed from `speckit.spec-kit-multi-sites.*` to `speckit.multi-sites.*`. Config folder/file renamed from `.specify/extensions/spec-kit-multi-sites/spec-kit-multi-sites-config.yml` to `.specify/extensions/multi-sites/multi-sites-config.yml`.
- **Breaking:** consolidated six commands (`specify`, `clarify`, `checklist`, `research`, `plan`, `tasks`) down to three: `speckit.multi-sites.setup`, `speckit.multi-sites.specify`, and `speckit.multi-sites.continue`.
- `setup` now owns the one-time sites-folder detection and spec-mode selection previously embedded in `specify`'s first two steps.
- `specify` now ends by asking whether to continue immediately into the `continue` workflow or stop and resume later.
- `continue` is a new state-machine command that detects a spec's current phase (Clarify → Plan → Tasks → Implement) from which companion files exist and runs the next one, asking after each phase whether to keep going or pause. The `research` step is now performed inline as part of the Plan phase instead of producing a separate file, and the readiness-checklist logic from the old `checklist` command is folded into the Clarify phase's gap detection.
- Added a new **Implement** phase (previously not automated) that works through `tasks.md`, writes the code, and checks off completed tasks. After all tasks are complete it recommends reviewing, testing, committing, and pushing — it never runs git commands itself.
- **Breaking:** in **Single specs** mode, specs are no longer flat files/folders with the target name embedded in the folder name (e.g. `specs/001-websiteA-login/`). Instead, each target (site name, or `core`) gets its own sub-folder under the shared root `specs/` folder (e.g. `specs/websiteA/001-login/spec.md`, `specs/core/001-auth/spec.md`), with independent auto-increment numbering per sub-folder and clean file names (`spec.md`, `plan.md`, `tasks.md`) inside — matching the layout already used by Targeted specs mode, just centralised under one root folder instead of living inside each site's own directory tree.
- `/speckit.multi-sites.specify` now registers every new spec in the shared config's `features:` list (`stage: "specify"`) instead of leaving state to be inferred purely from the filesystem.
- **Breaking:** `/speckit.multi-sites.continue` no longer asks which site/target a spec belongs to. It reads the `features:` list from the shared config, filters out anything already `stage: done`, and lets you pick directly from what's left (shown as `<target>/<id>`), determining and updating the phase (`stage`) straight from that entry. Specs that predate this tracking (not present in `features:`) are no longer auto-discovered from the filesystem — add them to the config manually (see `config-template.yml`) if you need to resume one.
- `/speckit.multi-sites.specify` now suggests a feature name derived from the user's original request at the "feature name" prompt, while still letting the user type their own instead of accepting the suggestion.
- Updated documentation to reflect support for any multi-site framework (not just Drupal).
- Updated installation instructions to use the full path with repository link.

### Removed

- `commands/clarify.md`, `commands/checklist.md`, `commands/plan.md`, `commands/research.md`, `commands/tasks.md` — logic merged into `commands/continue.md`.

## [1.6.0] — 2026-06-05

### Added

- `speckit.spec-kit-multi-sites.research` command — conducts technical research and documentation for a spec.
- `speckit.spec-kit-multi-sites.tasks` command — generates a granular implementation task list from the spec and plan.

### Changed

- Updated all commands to suggest the next logical step in the Spec Kit workflow.
- Updated README to document the full 6-step workflow (`specify` -> `clarify` -> `checklist` -> `research` -> `plan` -> `tasks`).

## [1.5.0] — 2026-06-05

### Changed

- Updated spec organisation to use feature-specific directories instead of placing flat files directly in the `specs/` folder.
- Standardized filenames within feature directories to [spec.md](spec.md) and [plan.md](plan.md).
- Maintained backward compatibility for legacy flat-file specs in all commands (`specify`, `clarify`, `checklist`, `plan`).
- Updated README to reflect the new directory structure and clean naming conventions.

## [1.4.0] — 2026-06-02

### Added

- `speckit.spec-kit-multi-sites.clarify` command — reviews a spec file, identifies empty sections, vague acceptance criteria, incomplete user stories, and unresolved open questions; collects answers from the user via quick-pick and updates the file in place
- `speckit.spec-kit-multi-sites.checklist` command — evaluates a spec against an 8-point readiness checklist (Overview, Goals, Non-Goals, User Stories, Acceptance Criteria, Open Questions, Target, Technical Notes) and reports pass/partial/fail per criterion
- `speckit.spec-kit-multi-sites.plan` command — generates a structured technical implementation plan (Summary, Architecture, Implementation Steps, File Changes, Dependencies, Testing Strategy, Risks, Open Questions) saved as a companion `*-plan.md` file next to the spec

### Changed

- `commands/specify.md` Step 8 next-steps now references the three new multi-site-aware commands (`clarify`, `checklist`, `plan`) instead of the generic `speckit.clarify` / `speckit.plan`
- README Workflow Integration section expanded with a command reference table explaining each command's purpose

## [1.3.1] — 2026-06-02

### Fixed

- Removed invalid `mode: agent` frontmatter from `commands/specify.md`; SpecKit command files only accept `description`, `tools`, and `scripts` in their frontmatter — the spurious field introduced in v1.1.0 caused the command to fail to register or execute correctly

## [1.3.0] — 2026-06-02

### Changed

- Expanded Usage section in README with step-by-step examples and quick-pick UI illustrations for all 6 steps

## [1.2.0] — 2026-06-02

### Changed

- Sites folder and spec mode are now asked only once per project; answers are persisted to `spec-kit-multi-sites-config.yml` and reused on subsequent runs

## [1.1.0] — 2026-06-02

### Fixed

- Command name now uses correct namespace: `speckit.spec-kit-multi-sites.specify`
- Added required `mode: agent` YAML frontmatter to command file for agent recognition
- Updated all documentation to reference correct command name

## [1.0.0] — 2026-05-29

### Added

- Initial release of the Multi-Sites Spec Kit extension.
- `speckit.spec-kit-multi-sites.specify` command with interactive multi-step flow.
- Auto-detection of sites folder for Drupal (`docroot/sites`, `web/sites`, `sites/`) and generic multi-site layouts.
- **Targeted specs mode**: per-site `specs/` folders with independent auto-increment counters.
- **Single specs mode**: shared root `specs/` folder with site-scoped counters embedded in file names.
- `core` target option for root-level shared feature specs.
- Standard spec file template (Overview, Goals, Non-Goals, User Stories, Acceptance Criteria, Technical Notes, Open Questions, References).
- Configuration template (`config-template.yml`) for locking in `sites_folder`, `spec_mode`, and `excluded_sites`.
- `.gitignore` with sensible defaults.
