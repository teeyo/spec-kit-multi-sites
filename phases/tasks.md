# Tasks

Require `$SPEC_PATH` and `$PLAN_PATH`; if either is missing, report it and stop without advancing the stage. If `$TASKS_PATH` already exists, ask for explicit confirmation before overwriting it in either mode. If the user declines, leave the file and stage unchanged.

In `complete` mode, invoke the native Spec Kit Tasks command using the router's native-command safeguards. Let it use its own templates, hooks, and structured task-generation workflow. Require successful completion and `$TASKS_PATH` in the selected feature; do not overwrite it with the simple format. If the native command needs more information from a simple spec or plan, let it ask the user rather than inventing requirements.

In `simple` mode, read the spec and plan and derive granular, actionable tasks. Use the plan's Implementation Steps and File Changes when present; otherwise use its technical decisions, project structure, and phases. Write `$TASKS_PATH` with feature name, spec path, plan path, target, date, and checkbox tasks grouped under Setup, Implementation, Testing & Verification, Documentation, and Review & Deployment. Omit irrelevant groups rather than adding empty placeholder tasks.

Report the spec and tasks paths, set `stage: "tasks"`. Go to the Analyze-or-Implement choice in the router.
