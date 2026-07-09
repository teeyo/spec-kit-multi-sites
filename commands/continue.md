---
description: Continue the multi-site spec workflow — runs the next appropriate step (clarify, plan, tasks, analyze, or implement) based on the current state of the spec
---

# speckit.multi-sites.continue

You are running the **Multi-Sites Continue** command. This is a single, smart command that picks up a feature wherever it was left off and carries it through the rest of the workflow: **Clarify → Plan → Tasks → (optional) Analyze → Implement**. All configuration for this extension lives in one shared file, `.specify/extensions/multi-sites/multi-sites-config.yml` — including the `features:` list that tracks every feature's target, folder, and current workflow `stage`. This command reads that entry to know which phase to run next, executes that phase, updates the `stage` field, and then asks whether to continue immediately to the next phase or stop and resume later. After Tasks, the user is offered a choice between running Analyze first or skipping straight to Implement.

Follow every step below exactly and in order. Do not skip steps.

**Important:** Whenever you need input from the user, always use the `vscode_askQuestions` tool. Never ask the user to type answers directly in the chat.

**Chained invocation:** If this command is being executed as a direct continuation from `/speckit.multi-sites.specify` within the same conversation (the user just chose "Continue now"), `$SITES_FOLDER`, `$SPEC_MODE`, `$TARGET`, `$FEATURE_DIR`, `$SPEC_PATH`, `$PLAN_PATH`, `$TASKS_PATH`, and `$STAGE` are already known from that run (the feature's config entry was already registered by `specify`). **Skip Steps 1 and 2 entirely** and jump straight to Step 3, starting at the **Clarify** phase.

---

## STEP 1 — Load Config

Read the file at:
`.specify/extensions/multi-sites/multi-sites-config.yml`

- If the file exists and contains non-empty `sites_folder` and `spec_mode` values, set `$SITES_FOLDER` and `$SPEC_MODE` accordingly, and parse the `features:` list (if present) into memory for Step 2.
- If either value is missing, blank, or the file does not exist, stop and tell the user:

  > **Project not configured yet.** Run `/speckit.multi-sites.setup` first — it only needs to be done once per project.

---

## STEP 2 — Choose the Feature to Continue

The `features:` list from the config loaded in Step 1 is the single source of truth for every feature's target, folder, and current `stage` (the _last completed_ phase: `specify`, `clarify`, `plan`, `tasks`, `analyze`, or `done`). **Never ask the user which site/target the feature belongs to** — that information is already stored per-feature in the config; only ask the user to pick the feature itself.

Filter `features:` down to entries where `stage` is **not** `done` — these are the features still in progress. Sort them by `updated`, most recent first.

- If there is at least one in-progress feature, use `vscode_askQuestions` to let the user pick one directly:

```
vscode_askQuestions({
  questions: [{
    header: "feature",
    question: "Which feature would you like to continue?",
    options: [
      { label: "<target>/<id>", description: "Stage: <stage>" },
      // ... one entry per in-progress feature (stage != done), most recently updated first
    ],
    allowFreeformInput: false
  }]
})
```

Set `$TARGET`, `$FEATURE_DIR` (`dir`), `$BRANCH_NAME` (`branch`), and `$STAGE` (`stage`) directly from the selected entry's fields. `$SPEC_MODE` stays as the global value already loaded in Step 1 (the mode is a project-level setting, not stored per feature). Then compute `$SPEC_PATH` = `$FEATURE_DIR/spec.md`, `$PLAN_PATH` = `$FEATURE_DIR/plan.md`, and `$TASKS_PATH` = `$FEATURE_DIR/tasks.md` (standard file names within the feature's directory). Go straight to Step 3.

- If `features:` is empty, or every tracked feature already has `stage: done`, stop and tell the user:

  > **Nothing to continue.** All tracked features are already fully implemented. Run `/speckit.multi-sites.specify` to start a new one.
  >
  > _(If you have specs created before this project tracked features in its config, they won't show up here automatically — add an entry for it under `features:` in `.specify/extensions/multi-sites/multi-sites-config.yml`, following the schema documented in `config-template.yml`.)_

---

## STEP 3 — Determine the Current Phase

Map `$STAGE` (from Step 2) to the phase to run now:

| `$STAGE`  | Phase to run now                                                         |
| --------- | ------------------------------------------------------------------------ |
| `specify` | Clarify                                                                  |
| `clarify` | Plan                                                                     |
| `plan`    | Tasks                                                                    |
| `tasks`   | _(none — see Step 3a below to let the user choose Analyze or Implement)_ |
| `analyze` | Implement                                                                |
| `done`    | _(none — see "If the Feature Is Already Fully Implemented" below)_       |

If `$STAGE` is `tasks`, check whether `$TASKS_PATH` already has at least one checked-off task (`- [x]`):

- If **yes** (implementation was already started and paused partway), skip Step 3a and go straight to Step 4, **Phase: Implement**, to resume where it left off.
- If **no** (Tasks just completed, implementation not yet started), go to **Step 3a** instead of Step 4.

Otherwise, proceed to the matching phase in Step 4.

---

## STEP 3a — Choose Analyze or Implement

This step runs whenever the Tasks phase has just completed (in this same run, or because `$STAGE` was already `tasks` when the command was resumed) **and no tasks have been checked off yet**. Use `vscode_askQuestions` to ask:

```
vscode_askQuestions({
  questions: [{
    header: "next_action",
    question: "Tasks are ready. What would you like to do next?",
    options: [
      { label: "Continue now — Analyze", description: "Cross-check spec, plan, and tasks for consistency before implementing", recommended: true },
      { label: "Continue now — Implement", description: "Skip analysis and start implementing right away" },
      { label: "Stop here — I'll continue later", description: "Run /speckit.multi-sites.continue whenever you're ready" }
    ],
    allowFreeformInput: false
  }]
})
```

- If **"Continue now — Analyze"**: go to Step 4, Phase: Analyze.
- If **"Continue now — Implement"**: go to Step 4, Phase: Implement (skipping Analyze).
- If **"Stop here"**, print:

  > No problem — run `/speckit.multi-sites.continue` whenever you're ready to move to the next step (`Analyze` or `Implement`).

  Leave the config's `stage` for this feature as `"tasks"` (unchanged) and end here.

---

## STEP 4 — Execute the Current Phase

### Phase: Clarify

**4.1 — Identify Gaps.** Review the spec content and produce an internal list of issues across these categories:

1. **Empty or placeholder sections** — sections that contain only an HTML comment (`<!-- ... -->`) or a bare `-` with no text after it.
2. **Vague acceptance criteria** — checkbox items that are not concretely testable (e.g., "works well", "is fast", "is user-friendly", "looks good").
3. **Unresolved open questions** — items in the "Open Questions" section that are not crossed out and have no resolution note.
4. **Incomplete user stories** — stories missing a role, an action, or a benefit in the "As a / I want / so that" structure.

If no issues are found, skip to 4.3 and report that the spec looks complete.

**4.2 — Collect Answers.** For each issue identified, use `vscode_askQuestions` to ask one focused question. Show the relevant excerpt from the spec as the `message` field. Group closely related questions in a single call (max three questions per call). Collect all answers before modifying the file. Then apply all collected answers to the spec file:

- Fill in empty sections with the user's text, formatted as bullet points where appropriate.
- Replace vague acceptance criteria with specific, testable conditions.
- Mark resolved open questions by striking them out with `~~text~~` and appending a resolution note, or move the answer to Technical Notes / Acceptance Criteria.
- Fill in incomplete user stories using the user's answers.

Rewrite `$SPEC_PATH` in place, preserving all structure and content not part of an identified issue.

**4.3 — Report.**

---

✅ **Spec clarified!**

- **File:** `$SPEC_PATH`
- **Updates made:** [list each section changed, or "No changes needed — spec was already complete"]

---

**4.4 — Update the config.** In `.specify/extensions/multi-sites/multi-sites-config.yml`, find this feature's entry under `features:` (matched by `id`/`dir`) and set `stage: "clarify"` and `updated: "$TODAY_DATETIME"` (current date and time, `YYYY-MM-DD HH:MM`).

Go to Step 5 with current phase = `Clarify` and next phase = `Plan`.

---

### Phase: Plan

**4.1 — Validate.** If the Overview, Goals, and Acceptance Criteria sections are all empty or placeholder-only, stop and tell the user:

> **Spec is not ready for planning.** Run `/speckit.multi-sites.continue` again to clarify the remaining gaps first.

**4.2 — Quick research (informal).** If the spec references any technical unknowns (unfamiliar libraries, integration points, architectural choices), briefly explore the codebase to inform the plan. This is inline research to sharpen the Architecture/Dependencies sections below — it does not produce a separate file.

**4.3 — Overwrite check.** If `$PLAN_PATH` already exists, ask:

```
vscode_askQuestions({
  questions: [{
    header: "overwrite",
    question: "A plan already exists for this spec. What would you like to do?",
    message: "Existing plan: `$PLAN_PATH`",
    options: [
      { label: "Regenerate plan", description: "Overwrite the existing plan", recommended: true },
      { label: "Cancel" }
    ],
    allowFreeformInput: false
  }]
})
```

If "Cancel", stop with a friendly message.

**4.4 — Generate the Plan.** Based on the full spec content, produce a technical implementation plan using the template below, substituting all `{{ }}` placeholders.

```markdown
# Implementation Plan: {{ $FEATURE_NAME | title-case }}

**Spec:** `{{ $SPEC_PATH }}`
**Target:** {{ $TARGET }}
**Spec mode:** {{ $SPEC_MODE }}
**Date:** {{ TODAY_DATE }}

---

## Summary

<!-- 2–3 sentence summary of what will be built and the key technical approach. -->

## Architecture

<!-- Describe the components, modules, or layers involved. Use bullet points or a short diagram. -->

-

## Implementation Steps

<!-- Ordered list of concrete implementation steps. Each step should be completable in one sitting. -->

1.
2.
3.

## File Changes

<!-- List the files expected to be created, modified, or deleted. -->

| Action | File | Reason |
| ------ | ---- | ------ |
| Create |      |        |

## Dependencies

<!-- External packages, services, APIs, or other specs that must be in place before starting. -->

-

## Testing Strategy

<!-- How will this feature be tested? Unit tests, integration tests, manual QA, e2e? -->

-

## Risks and Mitigations

<!-- Known risks and how to handle them. Leave blank if none identified. -->

-

## Open Questions

<!-- Technical unknowns that need resolution before or during implementation. -->

- [ ]
```

Save the file at `$PLAN_PATH` (create the parent directory if needed).

**4.5 — Report.**

---

✅ **Plan created!**

- **Spec:** `$SPEC_PATH`
- **Plan:** `$PLAN_PATH`

---

**4.6 — Update the config.** In `.specify/extensions/multi-sites/multi-sites-config.yml`, find this feature's entry under `features:` (matched by `id`/`dir`) and set `stage: "plan"` and `updated: "$TODAY_DATETIME"` (current date and time, `YYYY-MM-DD HH:MM`).

Go to Step 5 with current phase = `Plan` and next phase = `Tasks`.

---

### Phase: Tasks

**4.1 — Generate Tasks.** Read `$SPEC_PATH` and `$PLAN_PATH`. Derive a granular, actionable task list from the "Implementation Steps" and "File Changes" sections of the plan, using the template below.

```markdown
# Implementation Tasks: {{ $FEATURE_NAME | title-case }}

**Spec:** `{{ $SPEC_PATH }}`
**Plan:** `{{ $PLAN_PATH }}`
**Target:** {{ $TARGET }}
**Date:** {{ TODAY_DATE }}

---

## Development Tasks

<!-- High-level development phases and their granular tasks. -->

### [ ] Phase 1: Setup

- [ ]
- [ ]

### [ ] Phase 2: Implementation

- [ ]
- [ ]

### [ ] Phase 3: Testing & Verification

- [ ]
- [ ]

## Documentation

- [ ]

## Review & Deployment

- [ ]
```

Save the file at `$TASKS_PATH` (create the parent directory if needed).

**4.2 — Report.**

---

✅ **Tasks file created!**

- **Spec:** `$SPEC_PATH`
- **Tasks:** `$TASKS_PATH`

---

**4.3 — Update the config.** In `.specify/extensions/multi-sites/multi-sites-config.yml`, find this feature's entry under `features:` (matched by `id`/`dir`) and set `stage: "tasks"` and `updated: "$TODAY_DATETIME"` (current date and time, `YYYY-MM-DD HH:MM`).

Go to **Step 3a** to let the user choose between Analyze and Implement — do **not** use the generic Step 5 prompt for this phase.

---

### Phase: Analyze

**4.1 — Cross-Artifact Consistency Check.** Read `$SPEC_PATH`, `$PLAN_PATH`, and `$TASKS_PATH` in full. Compare them for:

1. **Uncovered requirements** — acceptance criteria or user stories in the spec with no corresponding task.
2. **Orphan tasks** — tasks that don't map back to any plan step or spec requirement.
3. **Contradictions** — places where the plan or tasks disagree with the spec's acceptance criteria.
4. **Missing file changes** — files listed in the plan's "File Changes" table with no matching task.

Build an internal list of findings. If none are found, skip to 4.3 and report that everything is consistent.

**4.2 — Resolve Findings.** For each finding that needs a decision, use `vscode_askQuestions` to ask the user how to resolve it (e.g., add a missing task, adjust the spec, or explicitly ignore it). Group closely related questions in a single call (max three questions per call). Apply the agreed resolutions to `$SPEC_PATH`, `$PLAN_PATH`, and/or `$TASKS_PATH` as needed.

**4.3 — Report.**

---

✅ **Analysis complete!**

- **Spec:** `$SPEC_PATH`
- **Plan:** `$PLAN_PATH`
- **Tasks:** `$TASKS_PATH`
- **Findings:** [list each finding and its resolution, or "No inconsistencies found"]

---

**4.4 — Update the config.** In `.specify/extensions/multi-sites/multi-sites-config.yml`, find this feature's entry under `features:` (matched by `id`/`dir`) and set `stage: "analyze"` and `updated: "$TODAY_DATETIME"` (current date and time, `YYYY-MM-DD HH:MM`).

Go to Step 5 with current phase = `Analyze` and next phase = `Implement`.

---

### Phase: Implement

**4.1 — Work Through Tasks.** Read `$TASKS_PATH`. Going in order, implement the code changes required for each unchecked task:

- Write or modify the actual project files needed to satisfy the task.
- If a task is ambiguous, underspecified, or blocked on a decision, use `vscode_askQuestions` to ask the user before proceeding.
- After completing a task, mark its checkbox as done (`- [x]`) in `$TASKS_PATH`.
- Continue to the next unchecked task until all tasks in the file are checked, or the user asks to stop.

**4.2 — Report.**

If **all tasks are now checked**:

---

✅ **Implementation complete!**

- **Spec:** `$SPEC_PATH`
- **Tasks:** `$TASKS_PATH`

**Next step:** Review your changes and run the project's tests. Once everything looks good, commit and push your changes.

---

**4.3 — Update the config.** In `.specify/extensions/multi-sites/multi-sites-config.yml`, find this feature's entry under `features:` (matched by `id`/`dir`) and set `stage: "done"` and `updated: "$TODAY_DATETIME"` (current date and time, `YYYY-MM-DD HH:MM`).

Do **not** ask to continue further, and do **not** run any git commit or push commands yourself — this is the final phase. Skip Step 5 entirely and end here.

If the user chose to **stop before all tasks were complete**, print instead:

---

⏸️ **Implementation paused.**

- **Tasks remaining:** [count of unchecked tasks]

Run `/speckit.multi-sites.continue` whenever you're ready to resume implementation.

---

Leave the config's `stage` for this feature as `"tasks"` (unchanged) so the next `continue` run resumes the Implement phase directly. Skip Step 5 and end here.

---

## STEP 5 — Ask to Continue or Stop

_(Skipped entirely for the Implement phase — see above. The Tasks phase uses Step 3a instead of this step.)_

After completing the Clarify, Plan, or Analyze phase, use `vscode_askQuestions` to ask:

```
vscode_askQuestions({
  questions: [{
    header: "next_action",
    question: "<Current phase> complete. What would you like to do next?",
    options: [
      { label: "Continue now — <next phase>", description: "Move straight to the <next phase> phase", recommended: true },
      { label: "Stop here — I'll continue later", description: "Run /speckit.multi-sites.continue whenever you're ready" }
    ],
    allowFreeformInput: false
  }]
})
```

- If the user selects **"Continue now"**: go back to Step 4 and execute the next phase (Clarify → Plan, Plan → Tasks, or Analyze → Implement) using the same `$SPEC_PATH` / `$PLAN_PATH` / `$TASKS_PATH` values already established — do not re-run Steps 1–2.
- If the user selects **"Stop here"**, print:

  > No problem — run `/speckit.multi-sites.continue` whenever you're ready to move to the next step (`<next phase>`).

---

## If the Feature Is Already Fully Implemented

If Step 3 finds `$STAGE` is already `done` (tracked in the config, or inferred in 2.2 because `$TASKS_PATH` exists and every task is already checked), skip Step 4 and print directly:

---

✅ **This feature is already fully implemented.**

- **Spec:** `$SPEC_PATH`
- **Tasks:** `$TASKS_PATH`

**Next step:** Review your changes and run the project's tests. Once everything looks good, commit and push your changes.

---
