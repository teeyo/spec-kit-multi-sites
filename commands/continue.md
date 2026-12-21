---
description: Continue the multi-site spec workflow, including optional checklist, analyze, and convergence steps
---

# speckit.multi-sites.continue

Resume a selected feature through Clarify → Plan → optional Checklist → Tasks → optional Analyze → Implement → optional Converge. The shared config `.specify/extensions/multi-sites/multi-sites-config.yml` tracks each feature; `.specify/feature.json` identifies the active native Spec Kit feature. Use `vscode_askQuestions` whenever user input is needed.

Before Step 1, acquire the project workflow lock using `.specify/extensions/multi-sites/phases/lock.md`. Follow that procedure for every exit. For a direct handoff from `specify`, reuse its `$LOCK_TOKEN`; the feature is already registered and active, and the paths and stage are known. Skip migration and Steps 1, 2, and 2a, and execute the chosen Clarify or Plan phase.

For a normal invocation, after acquiring the lock, run `.specify/extensions/multi-sites/scripts/config_migration.py --project-root <project-root>`. Report migration errors and stop before loading or changing feature state.

When updating a stage, match the feature by its normalized `dir`, not `id` alone: different sites can use the same ID. Preserve other config fields and entries, update `$STAGE` in memory, and stop with an error if the write fails. Set `$TODAY_DATE` to the current local date before running a phase.

## STEP 1 — Load Config

Read the shared config under the lock. If it is missing or lacks nonempty `sites_folder` or `spec_mode`, stop and tell the user to run `/speckit.multi-sites.setup`. Report YAML read or parse errors rather than treating them as empty configuration. Load `features`, `$SITES_FOLDER`, and `$SPEC_MODE`.

## STEP 2 — Select a Feature

List tracked features whose `stage` is not `done`, sorted by descending numeric prefix in `id` (there are no stored timestamps, so the feature number is used as a proxy for recency). **Target-derivation rule:** a feature's target is not stored; derive it from its `dir` and the project's `$SITES_FOLDER`. If `dir` starts with `$SITES_FOLDER/`, the target is the path segment immediately after it (layout `$SITES_FOLDER/<target>/specs/<id>`). Otherwise `dir` is under the root `specs/` folder: if it is exactly `specs/<id>`, the target is `core`; if it is `specs/<target>/<id>`, the target is that middle segment (which may itself be `core`).

Derive each listed feature's target with that rule so it can be shown to the user. If completed features exist, also offer **Review a completed feature** and let the user select one. If there are no features at all, report that and stop. Never ask for a separate site: each feature's target is derived from its folder, not asked for.

If there is exactly one in-progress feature and no completed features to offer for review, there is nothing to choose between: select that feature directly without asking, and tell the user which one was auto-selected. Otherwise use `vscode_askQuestions` to select one; display its derived target, ID, and stage.

From the selected entry set `$FEATURE_DIR` (`dir`) and `$STAGE`, and set `$TARGET` to the value already derived above. Compute `$SPEC_PATH`, `$PLAN_PATH`, and `$TASKS_PATH` as `spec.md`, `plan.md`, and `tasks.md` inside `$FEATURE_DIR`. Derive `$FEATURE_NAME` from the feature directory's basename, removing a leading three-digit prefix and hyphen if present. Continue to Step 2a.

## STEP 2a — Sync the Active Feature

After a feature is created or selected, synchronize Spec Kit's active feature before running another phase:

1. Require `$FEATURE_DIR` to be a nonempty path to an existing directory. Otherwise report it and stop without changing `.specify/feature.json`.
2. Set `feature_directory` to the feature directory relative to the project root with `/` separators when inside the project, or its absolute path otherwise. Normalize lexically without resolving symlinks.
3. If `.specify/feature.json` already contains that value, leave it unchanged. If it is absent or contains a different value, atomically create or replace it with serialized UTF-8 JSON, for example `{"feature_directory":"docroot/sites/website-alpha/specs/001-user-authentication"}`. Report unexpected read or write errors and stop.
4. If `SPECIFY_FEATURE_DIRECTORY` is set and points elsewhere, warn that native commands prioritize it; tell the user to clear or update the override. Do not silently change the environment.

On success go to Step 3, or return to `specify` if it called this step. Do not change the tracked stage merely by syncing.

## STEP 3 — Route by Stage

| Stage                 | Action                                                                                     |
| --------------------- | ------------------------------------------------------------------------------------------ |
| `specify`             | Offer Plan or Clarify if the specification-quality checklist is clean; otherwise Clarify   |
| `needs_clarification` | Clarify                                                                                    |
| `ready`               | Plan (Clarify was explicitly skipped)                                                      |
| `clarify`             | Plan                                                                                       |
| `plan`                | Offer Checklist, Tasks, or stop                                                            |
| `checklist`           | Tasks                                                                                      |
| `tasks`               | Offer Analyze, Implement, or stop; for legacy entries with checked tasks, resume Implement |
| `analyze`             | Implement                                                                                  |
| `implementing`        | Resume Implement                                                                           |
| `implemented`         | Offer Converge, finish without it, or stop                                                 |
| `converge`            | Implement convergence tasks                                                                |
| `done`                | For a completed feature selected for review, offer Converge or cancel                      |

If the stage is unknown, report it and stop without modifying it.

For `specify`, consider the built-in `$FEATURE_DIR/checklists/requirements.md` clean only if it exists, contains at least one checklist item, and all its items are checked (`[x]` or `[X]`). If clean, offer **Continue now — Plan**, **Continue now — Clarify**, or **Stop here**. On Plan, set `stage: "ready"` before loading Plan. On Clarify, load Clarify. On Stop, leave the stage unchanged. If the checklist is missing or has unchecked items, load Clarify.

For `tasks`, check for checked task items (`- [x]` or `- [X]`). If any exist, resume Implement for compatibility with features tracked before `implementing` was introduced; otherwise offer **Analyze**, **Implement**, or **Stop here**. Analyze remains optional and may apply user-approved fixes.

After Plan or for `stage: plan`, offer **Checklist**, **Tasks**, or **Stop here**. Recommend Checklist; if stopped, leave the stage as `plan`. After Implement or for `stage: implemented`, offer **Converge**, **Finish without convergence**, or **Stop here**. Finishing sets `stage: "done"`; stopping keeps `implemented`. For a selected `done` feature, offer only **Converge** or **Cancel**; cancel leaves it unchanged.

## STEP 4 — Execute the Selected Phase

Read only the selected phase file from `.specify/extensions/multi-sites/phases/`, then follow its instructions:

| Phase     | File           |
| --------- | -------------- |
| Clarify   | `clarify.md`   |
| Plan      | `plan.md`      |
| Checklist | `checklist.md` |
| Tasks     | `tasks.md`     |
| Analyze   | `analyze.md`   |
| Implement | `implement.md` |
| Converge  | `converge.md`  |

Do not load other phase files unless the user chooses to continue into that phase.

Before Plan or Tasks, read `planning_mode` from the shared config. Absent or blank means `simple` for compatibility; accept `simple` or `complete`, and report any other value or config read error without changing the stage.

For `complete` Plan or Tasks, invoke the installed native Spec Kit command using the current agent's supported invocation, and wait for it. Verify `.specify/feature.json` points to `$FEATURE_DIR` and that any `SPECIFY_FEATURE_DIRECTORY` and `SPECIFY_INIT_DIR` overrides match the selected feature and project. A mismatch must stop the phase before native execution. Pass the selected feature directory explicitly to native scripts via `SPECIFY_FEATURE_DIRECTORY` for the duration of their execution; if the integration cannot ensure this, report the limitation and stop rather than risk acting on another feature. Verify the active feature and required output again after completion. If the native command is unavailable, fails, is cancelled, or leaves required output missing, stop without advancing the stage. Never silently fall back to `simple`. Native tools that do not use the Multi-Sites lock can still change shared state; do not run them concurrently on another feature.

## STEP 5 — Continue or Stop

When a phase asks for the generic prompt, offer **Continue now — `<next phase>`** or **Stop here** using `vscode_askQuestions`. On Continue, return to Step 4 with the same feature and lock. On Stop, retain the last saved stage and end, releasing the lock.
