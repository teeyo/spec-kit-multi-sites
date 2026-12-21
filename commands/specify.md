---
description: Create a spec in the right site or core folder with per-site auto-incremented numbering
---

# speckit.multi-sites.specify

You are running the **Multi-Sites Specify** command. This is a multi-site-aware replacement for `/speckit.specify`. Follow every step below exactly and in order. Do not skip steps. Do not proceed to a later step until the previous step is complete.

**Important:** Whenever you need input from the user, always use the `vscode_askQuestions` tool to present a VS Code quick-pick or input box UI. Never ask the user to type answers directly in the chat.

Before Step 1, acquire the project workflow lock using `.specify/extensions/multi-sites/phases/lock.md`. Follow that procedure for every exit. Keep the lock and pass `$LOCK_TOKEN` when chaining directly to `continue`.

---

## CONFIG MIGRATION

Before loading project state, run `.specify/extensions/multi-sites/scripts/config_migration.py --project-root <project-root>`. Report migration errors and stop before creating files or changing the config.

---

## STEP 1 — Load Config

Read the file at:
`.specify/extensions/multi-sites/multi-sites-config.yml`

- If the file exists and contains non-empty `sites_folder` and `spec_mode` values, set `$SITES_FOLDER` and `$SPEC_MODE` accordingly. Load `excluded_sites` as a list of directory names, defaulting to `["all", "default"]` only when absent, and load `features` as a list of mappings, defaulting to `[]` only when absent. If either has an invalid type, report the invalid value and stop. Continue to Step 2.
- If either value is missing, blank, or the file does not exist, stop and tell the user:

  > **Project not configured yet.** Run `/speckit.multi-sites.setup` first — it only needs to be done once per project.

---

## STEP 2 — Choose the Target (Website or Core)

List the immediate sub-directories inside `$SITES_FOLDER`. Exclude directory names in `excluded_sites`, plus `.git` and `node_modules`, and exclude files. Sort alphabetically. If a remaining directory is named `core`, report that it conflicts with the reserved shared target and stop; the user can exclude or rename it.

If no sub-directories remain, `core` is the only possible target: set `$TARGET` to `core` directly without asking, and skip the rest of this step.

Otherwise use `vscode_askQuestions` to present the target list. Build the options dynamically:

```
vscode_askQuestions({
  questions: [{
    header: "target",
    question: "Where should this spec be created?",
    options: [
      { label: "core", description: "Shared core feature — top-level, applies to all websites" },
      { label: "<website-1>", description: "$SITES_FOLDER/<website-1>" },
      { label: "<website-2>", description: "$SITES_FOLDER/<website-2>" },
      // ... one entry per detected sub-directory
    ],
    allowFreeformInput: false
  }]
})
```

Store the answer as `$TARGET`.

---

## STEP 3 — Compute and Confirm the Next Spec Number

First, determine the search pattern and local directory:

- If `$SPEC_MODE` is `targeted`:
  - `$SPEC_DIR` = (`$TARGET` is `core`) ? `specs/` : `$SITES_FOLDER/$TARGET/specs/`
  - Pattern: `[0-9][0-9][0-9]-*`
- If `$SPEC_MODE` is `single`:
  - `$SPEC_DIR` = `specs/$TARGET/` (e.g. `specs/core/`, `specs/website-alpha/`) — a dedicated sub-folder per target, shared under one root `specs/` folder.
  - Pattern: `[0-9][0-9][0-9]-*`

### 3.1 — Detect Existing Prefixes

Run the installed extension's `scripts/feature_numbering.py` with the Python interpreter selected for the lock:

- Pass `--project-root=<project-root>`, `--target=<target>`, and `--spec-dir=<spec-dir>` as separate arguments.
- For every config `features:` entry whose target derives (see the target-derivation rule in `continue.md`, Step 2) to `$TARGET`, pass a separate `--tracked-id=<id>`, including entries from other spec organisation modes. If a matching entry's `id` is not a string, report it and stop.
- Parse the JSON result into `$TARGET_KEY`, the used-number set, and `$SUGGESTED_NUM`. If the helper fails, report its error and stop.

The helper checks local feature directories, tracked IDs, and local or cached remote `multi-sites/$TARGET_KEY/NNN-*` refs. It does not count branches for other targets. Old unqualified branches cannot be attributed to a target; inform the user that unmerged legacy branches are not included. Remote-tracking refs may be stale: say so and let the user update them separately if needed. Do not fetch automatically or claim numbering is gapless or race-free across different clones.

### 3.2 — Calculate and Confirm Increment

`$SUGGESTED_NUM` is the highest used number plus one, or `001` if none exists. If it is null because the highest used number is `999`, explain that automatic numbering cannot advance and ask for an unused three-digit number manually.

When a suggestion exists, use `vscode_askQuestions` to confirm the number or allow manual entry:

```javascript
vscode_askQuestions({
  questions: [
    {
      header: "next_num_choice",
      question: "Confirm the spec number prefix:",
      options: [
        {
          label: "$SUGGESTED_NUM",
          description: "Auto-incremented (recommended)",
          recommended: true,
        },
        {
          label: "Enter manually",
          description: "Type a custom 3-digit prefix",
        },
      ],
      allowFreeformInput: false,
    },
  ],
});
```

- If there is no suggestion or the user selects "Enter manually", call `vscode_askQuestions` to collect the number:

```javascript
vscode_askQuestions({
  questions: [
    {
      header: "manual_num",
      question: "Enter the 3-digit prefix for this spec (e.g. 005):",
    },
  ],
});
```

Validate the final value is exactly three digits and not already among the collected numbers for this target; otherwise report the problem and ask again. Store the confirmed value as `$NEXT_NUM`.

---

## STEP 4 — Collect the Feature Description and Name

Use the user's original request that triggered this command as `$FEATURE_DESCRIPTION`. Preserve the full description, not just its name. If it is missing or only names a feature without describing what it should do, use `vscode_askQuestions` to ask what the feature should do and why. If the user does not provide a usable description, explain that one is needed and stop before creating files.

Derive `$SUGGESTED_NAME` by summarising `$FEATURE_DESCRIPTION` into 2–5 lowercase words separated by hyphens — e.g. "let users reset their password via a link sent by email" becomes `password-reset`.

Use `vscode_askQuestions` to ask for the feature name. If a suggestion was derived, offer it as a recommended option while still letting the user type their own instead:

```
vscode_askQuestions({
  questions: [{
    header: "feature_name",
    question: "What is the name of this feature?",
    message: "Suggested based on your request — accept it, or type your own using lowercase words separated by hyphens, e.g. `user-authentication`, `product-catalog`.",
    options: [
      { label: "$SUGGESTED_NAME", description: "Suggested from your request", recommended: true }
    ],
    allowFreeformInput: true
  }]
})
```

If no suggestion can be derived, omit the `options` array and ask as a plain free-text question instead:

```
vscode_askQuestions({
  questions: [{
    header: "feature_name",
    question: "What is the name of this feature?",
    message: "Use lowercase words separated by hyphens, e.g. `user-authentication`, `product-catalog`"
  }]
})
```

Store the answer as `$FEATURE_NAME`. Normalise it: lowercase, replace spaces with hyphens, remove any characters that are not alphanumeric or hyphens. If the result is empty, explain the problem and ask again.

---

## STEP 5 — Determine the Final File Path and Branch Name

Compute (the same rule applies to both modes — `$SPEC_DIR` already points at the correct location from Step 3, whether that's a per-site folder inside the site's own directory tree, or a per-target sub-folder inside the shared root `specs/` folder):

- `$FEATURE_DIRNAME` = `$NEXT_NUM-$FEATURE_NAME`
- `$FEATURE_DIR` = `$SPEC_DIR/$FEATURE_DIRNAME`
- `$SPEC_PATH` = `$FEATURE_DIR/spec.md`
- `$BRANCH_NAME` = `multi-sites/$TARGET_KEY/$NEXT_NUM-$FEATURE_NAME`

Validate `$BRANCH_NAME` with `git check-ref-format --branch`; if it fails, explain the error and stop before creating files.

Use `vscode_askQuestions` to show a confirmation prompt before creating anything:

```
vscode_askQuestions({
  questions: [{
    header: "confirm",
    question: "Ready to create the spec — confirm the details below:",
    message: "**Mode:** `$SPEC_MODE` | **Target:** `$TARGET` | **Folder:** `$FEATURE_DIR` | **Branch:** `$BRANCH_NAME`",
    options: [
      { label: "Create spec", recommended: true },
      { label: "Cancel" }
    ],
    allowFreeformInput: false
  }]
})
```

If the user selects "Cancel", stop here with a friendly message.

---

## STEP 6 — Draft and Create the Specification

1. **Avoid overwriting.** Before drafting, check whether `$SPEC_PATH`, `$FEATURE_DIR/checklists/requirements.md`, or a tracker entry for this normalized `$FEATURE_DIR` already exists. If any exists, report the conflict and stop without overwriting or registering a duplicate; let the user choose another feature name or number on a new run.
2. **Draft from the request.** Use `$FEATURE_DESCRIPTION`, the user's answers, and relevant project context to populate the structure below with the feature's actual scope and behavior. Describe what users need and why; include technical constraints only when supplied or established by project context. Write concrete user stories, testable functional requirements and acceptance criteria, and measurable success criteria where supported. Record reasonable assumptions explicitly; do not invent facts, requirements, metrics, or decisions. For optional sections with no information, state that it was not specified rather than leaving placeholder comments or empty bullets.
3. **Resolve material ambiguity.** Identify up to three questions whose answers materially affect scope, user experience, or acceptance. Use `vscode_askQuestions` to ask focused questions and incorporate the answers into the draft. Do not ask the user to repeat information already supplied. If a question is declined or remains unanswered, record it as an unchecked item in **Open Questions**, label the affected requirement as unresolved, and do not present a guessed answer as fact.
4. Create `$FEATURE_DIR` if needed and write the populated draft to `$SPEC_PATH`. Create and evaluate `$FEATURE_DIR/checklists/requirements.md` as described in **Specification Quality Checklist** below. If a write fails, report the error and any files already created, then stop without registering the feature or reporting success.
5. Register the feature in the shared config file at `.specify/extensions/multi-sites/multi-sites-config.yml` — this is the single place that tracks every feature and its current workflow stage, and it's what `/speckit.multi-sites.continue` reads from instead of re-scanning the filesystem. If the `features:` key does not exist yet, add it. Append a new entry:

   ```yaml
   features:
     - id: "$FEATURE_DIRNAME"
       dir: "$FEATURE_DIR"
       stage: "specify"
   ```

   The spec mode is a global, project-level setting already stored at the top of the config (`spec_mode:`), so it is not repeated per feature. Likewise, `spec.md`, `plan.md`, and `tasks.md` are standard file names inside `$FEATURE_DIR`, so only the directory is stored — not each file path. The target is derivable from `$FEATURE_DIR`'s path (see the target-derivation rule in `continue.md`, Step 2) and the branch name is only a one-time suggestion shown below, so neither is persisted either.

   If registration fails, report the error and the spec and checklist paths; do not report success or create a duplicate entry. Tell the user to fix the config error and manually register the existing feature using the documented `features:` schema, or create a feature under a different name.

6. Make the new feature active in Spec Kit by following **Step 2a — Sync the Active Feature** in `.specify/extensions/multi-sites/commands/continue.md`, using this `$FEATURE_DIR`. Complete the sync before reporting success or offering to continue. If it fails, stop and report that the spec and tracker entry were already created; the user can fix the error and select the feature with `/speckit.multi-sites.continue` to retry.

---

### Spec File Template

```markdown
# {{ $FEATURE_NAME | title-case }}

**Target:** {{ $TARGET }}  
**Spec mode:** {{ $SPEC_MODE }}  
**Spec ID:** {{ $FEATURE_DIRNAME }}  
**Date:** {{ TODAY_DATE }}

---

## Overview

{{ What the feature does and why it is needed }}

## Goals

{{ Goals supported by the request }}

## Non-Goals

{{ Explicit scope exclusions, or "Not specified" }}

## User Stories

{{ Concrete stories in "As a [role], I want [action] so that [benefit]" format }}

## Functional Requirements

{{ Testable requirements labeled FR-001, FR-002, etc. }}

## Acceptance Criteria

{{ Concrete, testable Given / When / Then scenarios or checkbox statements }}

## Success Criteria

{{ Verifiable outcomes and measurable targets where supported; identify missing targets as unresolved }}

## Assumptions

{{ Explicit assumptions, or "None identified" }}

## Technical Notes

{{ Known constraints and dependencies, or "Not specified" }}

## Open Questions

{{ Unanswered material questions as unchecked items, or "None at this time" }}

## References

{{ Relevant references, or "None provided" }}
```

Replace every `{{ ... }}` instruction with feature-specific content or the indicated explicit status; do not leave template instructions in the generated file.

---

### Specification Quality Checklist

Create `$FEATURE_DIR/checklists/requirements.md` with the following items. Evaluate each against the actual drafted spec: mark it `[x]` only if satisfied, otherwise leave it `[ ]` and add a short note identifying the gap. This built-in checklist records specification quality, not implementation progress.

```markdown
# Specification Quality Checklist: {{ $FEATURE_NAME }}

**Feature:** [spec.md](../spec.md)

## Content Quality

- [ ] The feature's purpose and scope are clear.
- [ ] User stories describe the actors, actions, and benefits.
- [ ] Assumptions and dependencies are identified where applicable.

## Requirement Completeness

- [ ] Functional requirements are clear and testable.
- [ ] Acceptance criteria cover the described user scenarios.
- [ ] Success criteria are verifiable and measurable where appropriate.
- [ ] Material open questions are resolved.

## Notes

{{ Unresolved gaps, or "No unresolved quality gaps identified." }}
```

Replace the checkbox states based on the evaluation; do not mark unresolved items complete. If gaps remain, report them with the checklist path and recommend Clarify. This built-in checklist may later be reevaluated by Clarify; custom checklists remain reviewer-owned.

---

## STEP 7 — Confirm, Report, and Offer to Continue

After creating the file, print:

---

✅ **Spec created successfully!**

- **File:** `$SPEC_PATH`
- **Quality checklist:** `$FEATURE_DIR/checklists/requirements.md` ([all checks passed, or list unresolved gaps])
- **Target:** `$TARGET`
- **Mode:** `$SPEC_MODE`

_Tip: To switch to a new Git branch for this feature, run:_

```
git checkout -b $BRANCH_NAME
```

---

Then use `vscode_askQuestions` to ask what to do next. If the quality checklist contains at least one item and all items are checked, offer **Continue now — plan**, **Continue now — clarify this spec**, and **Stop here**. Recommend Plan in that case. If any checklist item is unchecked or the checklist has no items, offer only Clarify and Stop:

```
vscode_askQuestions({
  questions: [{
    header: "next_action",
    question: "What would you like to do next?",
    options: [
      { label: "Continue now — plan", description: "Proceed directly to planning", recommended: true },
      // Include Plan only when every quality-checklist item is checked.
      { label: "Continue now — clarify this spec", description: "Review the spec for gaps and ambiguities" },
      { label: "Stop here — I'll continue later", description: "Run /speckit.multi-sites.continue whenever you're ready" }
    ],
    allowFreeformInput: false
  }]
})
```

- If the user selects **"Continue now — plan"**, set this feature's `stage: "ready"` in the config, matching by `dir`; also set `$STAGE` to `ready`. If the update fails, report the error and stop. Then hand off to `.specify/extensions/multi-sites/commands/continue.md` and load its Plan phase.
- If the user selects **"Continue now — clarify this spec"**, hand off to `.specify/extensions/multi-sites/commands/continue.md` and load its Clarify phase without changing the stage first.
- For either handoff, pass `$LOCK_TOKEN`, `$FEATURE_DIR`, `$FEATURE_NAME`, `$SPEC_PATH`, `$PLAN_PATH` (`$FEATURE_DIR/plan.md`), `$TASKS_PATH` (`$FEATURE_DIR/tasks.md`), `$TARGET`, `$SPEC_MODE`, and `$STAGE`; skip `continue` Steps 1, 2, and 2a because the entry and active feature are already established. Continue the chain described there, including its optional phases, without releasing the lock between phases.
- If the user selects **"Stop here — I'll continue later"**, print:

  > No problem — run `/speckit.multi-sites.continue` whenever you're ready to move to the next step (clarify).

---
