---
description: Create a spec in the right site or core folder with per-site auto-incremented numbering
---

# speckit.multi-sites.specify

You are running the **Multi-Sites Specify** command. This is a multi-site-aware replacement for `/speckit.specify`. Follow every step below exactly and in order. Do not skip steps. Do not proceed to a later step until the previous step is complete.

**Important:** Whenever you need input from the user, always use the `vscode_askQuestions` tool to present a VS Code quick-pick or input box UI. Never ask the user to type answers directly in the chat.

---

## STEP 1 — Load Config

Read the file at:
`.specify/extensions/multi-sites/multi-sites-config.yml`

- If the file exists and contains non-empty `sites_folder` and `spec_mode` values, set `$SITES_FOLDER` and `$SPEC_MODE` accordingly and continue to Step 2.
- If either value is missing, blank, or the file does not exist, stop and tell the user:

  > **Project not configured yet.** Run `/speckit.multi-sites.setup` first — it only needs to be done once per project.

---

## STEP 2 — Choose the Target (Website or Core)

List the immediate sub-directories inside `$SITES_FOLDER`. Exclude any directory named `all`, `default`, `.git`, `node_modules`, or any file (not folder). Sort alphabetically.

Use `vscode_askQuestions` to present the target list. Build the options dynamically:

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

Try to collect all existing 3-digit prefixes from two sources:

1. **Remote Branches:** Run `git branch -r`. Look for branch names that end with a 3-digit number and a hyphen (e.g., `origin/001-feature`).
2. **Local Folders:** List the contents of `$SPEC_DIR` (if it exists). Look for items starting with a 3-digit number and a hyphen.

Collect all unique numbers found from these sources. Checking remote branches in addition to local folders is required — it's what keeps the suggested number correct and gapless even when a teammate has already pushed a branch for the next number but hasn't merged it (or its local spec folder isn't present in this checkout yet).

### 3.2 — Calculate and Confirm Increment

- `$SUGGESTED_NUM` = (highest number found + 1), formatted as a 3-digit zero-padded string (e.g., `1` → `001`, `12` → `012`).
- If no numbers were found, `$SUGGESTED_NUM` = `001`.

Use `vscode_askQuestions` to confirm the number or allow manual entry:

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

- If the user selects "Enter manually", call `vscode_askQuestions` again to collect the number:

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

Store the final confirmed value as `$NEXT_NUM`.

---

## STEP 4 — Ask for the Feature Name

Derive `$SUGGESTED_NAME` by summarising the user's original request that triggered this command (the message describing what they want to build) into 2–5 lowercase words separated by hyphens — e.g. a request like "let users reset their password via a link sent by email" becomes `password-reset`. If the request gave no usable description (e.g. the command was invoked with no other context), skip the suggestion.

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

If no suggestion could be derived, omit the `options` array and ask as a plain free-text question instead:

```
vscode_askQuestions({
  questions: [{
    header: "feature_name",
    question: "What is the name of this feature?",
    message: "Use lowercase words separated by hyphens, e.g. `user-authentication`, `product-catalog`"
  }]
})
```

Store the answer as `$FEATURE_NAME`. Normalise it: lowercase, replace spaces with hyphens, remove any characters that are not alphanumeric or hyphens.

---

## STEP 5 — Determine the Final File Path and Branch Name

Compute (the same rule applies to both modes — `$SPEC_DIR` already points at the correct location from Step 3, whether that's a per-site folder inside the site's own directory tree, or a per-target sub-folder inside the shared root `specs/` folder):

- `$FEATURE_DIRNAME` = `$NEXT_NUM-$FEATURE_NAME`
- `$FEATURE_DIR` = `$SPEC_DIR/$FEATURE_DIRNAME`
- `$SPEC_PATH` = `$FEATURE_DIR/spec.md`
- `$BRANCH_NAME` = `$NEXT_NUM-$FEATURE_NAME`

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

## STEP 6 — Create the Spec Directory and File

1. If `$FEATURE_DIR` does not exist, create it (including any intermediate directories).
2. Create the file `$SPEC_PATH` with the template below, substituting all `{{ }}` placeholders.
3. Register the feature in the shared config file at `.specify/extensions/multi-sites/multi-sites-config.yml` — this is the single place that tracks every feature and its current workflow stage, and it's what `/speckit.multi-sites.continue` reads from instead of re-scanning the filesystem. If the `features:` key does not exist yet, add it. Append a new entry:

   ```yaml
   features:
     - id: "$FEATURE_DIRNAME"
       target: "$TARGET"
       dir: "$FEATURE_DIR"
       branch: "$BRANCH_NAME"
       stage: "specify"
       created: "$TODAY_DATETIME"
       updated: "$TODAY_DATETIME"
   ```

   `$TODAY_DATETIME` is the current date and time in `YYYY-MM-DD HH:MM` format. The spec mode is a global, project-level setting already stored at the top of the config (`spec_mode:`), so it is not repeated per feature. Likewise, `spec.md`, `plan.md`, and `tasks.md` are standard file names inside `$FEATURE_DIR`, so only the directory is stored — not each file path.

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

<!-- Describe the feature in 2–4 sentences. What does it do? Why is it needed? -->

## Goals

<!-- List the main goals this feature should achieve. Use bullet points. -->

-

## Non-Goals

<!-- Explicitly state what this feature does NOT cover. -->

-

## User Stories

<!-- Use the format: As a [role], I want [action] so that [benefit]. -->

- As a , I want so that .

## Acceptance Criteria

<!-- Concrete, testable criteria. Each item should start with "Given / When / Then" or be a clear checkbox statement. -->

- [ ]
- [ ]

## Technical Notes

<!-- Any known constraints, dependencies, or architectural decisions relevant to this feature. Leave blank if not yet known. -->

## Open Questions

<!-- Questions that need to be resolved before or during implementation. -->

- [ ]

## References

<!-- Links to related specs, documentation, design files, or tickets. -->

-
```

---

## STEP 7 — Confirm, Report, and Offer to Continue

After creating the file, print:

---

✅ **Spec created successfully!**

- **File:** `$SPEC_PATH`
- **Target:** `$TARGET`
- **Mode:** `$SPEC_MODE`

_Tip: To switch to a new Git branch for this feature, run:_

```
git checkout -b $BRANCH_NAME
```

---

Then use `vscode_askQuestions` to ask what to do next:

```
vscode_askQuestions({
  questions: [{
    header: "next_action",
    question: "What would you like to do next?",
    options: [
      { label: "Continue now — clarify this spec", description: "Review the spec for gaps and ambiguities right away", recommended: true },
      { label: "Stop here — I'll continue later", description: "Run /speckit.multi-sites.continue whenever you're ready" }
    ],
    allowFreeformInput: false
  }]
})
```

- If the user selects **"Continue now — clarify this spec"**: immediately begin executing the workflow described in `commands/continue.md`, starting at the **Clarify phase**, using this spec directly — set `$FEATURE_DIR`, `$SPEC_PATH`, `$PLAN_PATH` (`$FEATURE_DIR/plan.md`), `$TASKS_PATH` (`$FEATURE_DIR/tasks.md`), `$TARGET`, `$SPEC_MODE`, and `$STAGE` (`"specify"`) to the values already established in this run, and **skip Steps 1–2 of `continue.md`** (config loading and feature selection are already resolved — the entry was just registered in Step 6 above, so `continue.md` should update that same entry rather than create a new one). Continue the chain from there exactly as described in that file (Clarify → Plan → Tasks → Implement, asking after each phase whether to continue).
- If the user selects **"Stop here — I'll continue later"**, print:

  > No problem — run `/speckit.multi-sites.continue` whenever you're ready to move to the next step (clarify).

---
