# Clarify

Read `$SPEC_PATH`. Identify empty or placeholder sections, vague acceptance criteria, unresolved open questions or requirements, and incomplete user stories.

For each material issue, use `vscode_askQuestions` to ask a focused question, grouping at most three related questions per call. Collect available answers before editing. Leave declined or unanswered questions unresolved; do not invent answers. Apply answers to the relevant sections, mark resolved questions with a resolution, and preserve unrelated content.

If `$FEATURE_DIR/checklists/requirements.md` exists, reevaluate its built-in specification-quality items even if no spec changes were needed. Check an item only when satisfied and update its notes with remaining gaps. Never change custom checklist files or their review markers.

Report the spec path, changes, and remaining gaps. If a material question or requirement remains unresolved, set `stage: "needs_clarification"` and stop; the user can resume Clarify later.

Otherwise set the feature's `stage: "clarify"`. Go to the generic continue-or-stop prompt with next phase `Plan`.
