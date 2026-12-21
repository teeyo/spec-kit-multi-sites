# Implement

Require `$TASKS_PATH`. If `$FEATURE_DIR/checklists/` exists, report checked and unchecked counts for each checklist. Treat checklist files and markers as read-only. If any items are unchecked, ask whether to proceed; stop without changing the stage if the user declines.

Read the tasks and any established `.specify/memory/constitution.md`. Identify actual task checklist items (`- [ ]`, `- [x]`, or `- [X]`), not headings. If there are no task items, report the problem and stop without advancing the stage. Set `stage: "implementing"` **before** starting or resuming work.

Work through unchecked tasks in order, following the constitution. Write or modify the required project files and ask the user when a task is ambiguous or blocked. Mark each task `- [x]` only after completing it. If work stops or fails, report the remaining work and leave the stage as `implementing`.

When all task items are checked, report completion, set `stage: "implemented"`. Go to the Converge/finish/pause choice in the router. Never commit or push.
