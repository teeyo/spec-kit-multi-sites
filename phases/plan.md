# Plan

Check that `$SPEC_PATH` exists; if it is missing, report the path and stop without changing the stage. Check that Overview, Goals, and Acceptance Criteria are each present and nonempty and that material questions and requirements are resolved. If any section is missing or placeholder-only or a material question or requirement is unresolved, report the specific gaps, set `stage: "needs_clarification"`, then stop so the user can resume Clarify.

Read any established `.specify/memory/constitution.md` and apply its principles. Flag conflicts and ask the user to resolve them before proceeding; do not silently change the constitution.

If `$PLAN_PATH` already exists, use `vscode_askQuestions` to ask whether to regenerate it or cancel. Cancel leaves it and the stage unchanged.

In `complete` mode, invoke the native Spec Kit Plan command using the router's native-command safeguards. Let it use its own templates, hooks, and design-artifact workflow. Require successful completion and `$PLAN_PATH` in the selected feature; do not overwrite it with the simple template.

In `simple` mode, briefly explore the codebase when technical unknowns require it. Based on the full spec, create `$PLAN_PATH` with these sections: Summary, Architecture, Implementation Steps, File Changes (an action/file/reason table), Dependencies, Testing Strategy, Risks and Mitigations, and Open Questions. Include the spec path, target, spec mode, feature name, and date. Populate the sections with concrete, relevant details instead of leaving template placeholders.

Report the spec and plan paths, set `stage: "plan"`. Go to the Checklist-or-Tasks choice in the router.
