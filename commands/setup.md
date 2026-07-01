---
description: Configure the sites folder and spec organisation mode for this project (run once per project)
---

# speckit.multi-sites.setup

You are running the **Multi-Sites Setup** command. This command configures the two project-level settings that every other Multi-Sites command depends on: the sites folder and the spec organisation mode. Run it once per project — the answers are saved and reused automatically. Everything this extension needs lives in one shared file, `.specify/extensions/multi-sites/multi-sites-config.yml`: these project settings, plus the auto-managed list of every feature created by `specify` and its current workflow stage (used by `continue`).

Follow every step below exactly and in order. Do not skip steps.

**Important:** Whenever you need input from the user, always use the `vscode_askQuestions` tool to present a VS Code quick-pick or input box UI. Never ask the user to type answers directly in the chat.

---

## STEP 1 — Load or Detect the Sites Folder

**First**, check whether the project already has a saved config by reading the file at:
`.specify/extensions/multi-sites/multi-sites-config.yml`

- If the file exists **and** contains a non-empty `sites_folder` value, tell the user the current value and ask (via `vscode_askQuestions`) whether they want to keep it or change it. If they keep it, set `$SITES_FOLDER` to that value and **skip the rest of this step**.
- Otherwise, continue below.

Scan the project's directory structure to find the folder that contains the individual website sub-folders.

Apply the following detection rules, in priority order:

1. **Drupal multi-site** — look for `docroot/sites/` or `web/sites/` or `sites/`. A Drupal sites folder contains sub-directories that each have a `settings.php` or `settings.local.php` file inside them.
2. **Generic CMS / framework** — look for any folder named `sites/`, `webs/`, `domains/`, `tenants/`, `apps/`, or `vhosts/` at the root or one level deep that contains at least two sub-directories.
3. **Custom** — if no candidate is found automatically, set `detected_sites_folder` to `null`.

Use `vscode_askQuestions` to confirm the detected folder with the user. Build the options list as follows:

- If a folder was detected, include it as the first option marked as recommended.
- Always include an "Enter manually" option at the end.

```
vscode_askQuestions({
  questions: [{
    header: "sites_folder",
    question: "Which folder contains your website sub-folders?",
    options: [
      { label: "<detected_sites_folder>", description: "Auto-detected", recommended: true },
      { label: "Enter manually", description: "Type a custom path" }
    ]
  }]
})
```

- If the user selects "Enter manually", call `vscode_askQuestions` again with a free-text question (no options) to collect the path.
- If no folder was detected, call `vscode_askQuestions` directly with a free-text question asking for the path.

Store the confirmed value as `$SITES_FOLDER`.

**After confirming**, persist the value so this question is never asked again for this project:

- If `.specify/extensions/multi-sites/multi-sites-config.yml` does not exist, create it with the content:
  ```yaml
  sites_folder: "$SITES_FOLDER"
  features: []
  ```
- If it already exists but `sites_folder` is blank, commented out, or being changed, update that line to set `sites_folder: "$SITES_FOLDER"`.

---

## STEP 2 — Load or Choose the Spec Mode

**First**, check `.specify/extensions/multi-sites/multi-sites-config.yml`:

- If the file exists **and** contains a non-empty `spec_mode` value of either `targeted` or `single`, tell the user the current value and ask whether they want to keep it or change it. If they keep it, set `$SPEC_MODE` to that value and **skip the rest of this step**.
- Otherwise, continue below.

Use `vscode_askQuestions` to ask the user to choose the spec organisation mode:

```
vscode_askQuestions({
  questions: [{
    header: "spec_mode",
    question: "How would you like to organise your specs?",
    options: [
      {
        label: "Targeted specs",
        description: "Each site has its own specs/ folder with independent numbering (recommended for large multi-site projects)",
        recommended: true
      },
      {
        label: "Single specs",
        description: "All specs share a root specs/ folder, split into a sub-folder per site (or core) with independent numbering"
      }
    ],
    allowFreeformInput: false
  }]
})
```

Map the selection: "Targeted specs" → `targeted`, "Single specs" → `single`.

Store the choice as `$SPEC_MODE`.

**After confirming**, persist the value to `.specify/extensions/multi-sites/multi-sites-config.yml`:

- If `spec_mode` is already a line in the file (even commented out), update it to `spec_mode: "$SPEC_MODE"`.
- If the line does not exist, append `spec_mode: "$SPEC_MODE"` to the file.

---

## STEP 3 — Report

Print:

---

✅ **Multi-Sites setup complete!**

- **Sites folder:** `$SITES_FOLDER`
- **Spec mode:** `$SPEC_MODE`
- **Config:** `.specify/extensions/multi-sites/multi-sites-config.yml` (also tracks every feature's workflow stage — nothing else to configure)

**Next step:** Run `/speckit.multi-sites.specify` to create your first spec.

---
