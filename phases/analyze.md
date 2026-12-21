# Analyze

Compare `$SPEC_PATH`, `$PLAN_PATH`, and `$TASKS_PATH` for requirements or user stories without tasks, orphan tasks, contradictions, and planned file changes without matching tasks.

For large artifacts, first inspect headings, requirement identifiers, task identifiers, and relevant excerpts; retrieve additional sections as needed. Ensure the entire relevant scope is checked, reading full files when excerpts cannot establish coverage. Do not omit findings merely to reduce context.

For findings needing a decision, use `vscode_askQuestions`, grouping at most three related questions per call. Apply agreed resolutions to the spec, plan, and/or tasks, preserving unrelated content. Report each finding and its resolution, or report that none were found.

Set `stage: "analyze"`. Go to the generic continue-or-stop prompt with next phase `Implement`.
