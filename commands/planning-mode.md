---
description: Change the project-wide planning and task generation mode
---

# speckit.multi-sites.planning-mode

Change the project-wide Simple or Complete mode for future Plan and Tasks phases without rerunning setup. Use `vscode_askQuestions` whenever user input is needed.

Before reading or writing the config, acquire the project workflow lock using `.specify/extensions/multi-sites/phases/lock.md`. Follow that procedure for every exit, including cancellation and errors.

Run `.specify/extensions/multi-sites/scripts/config_migration.py --project-root <project-root>` before reading config state. Report migration errors and stop.

Read and follow `.specify/extensions/multi-sites/phases/planning-mode.md`. If the selection is cancelled or fails, stop and release the lock without reporting a change. On success, report the selected mode and that it applies to subsequent Plan and Tasks phases for all features; existing artifacts are not regenerated. Release the lock before ending.
