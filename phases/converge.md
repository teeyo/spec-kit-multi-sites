# Converge

Require `$SPEC_PATH`, `$PLAN_PATH`, and `$TASKS_PATH`; report any missing paths and stop without changing the stage. Converge is available only after implementation has run.

Read the spec, plan, tasks, and any established `.specify/memory/constitution.md`. Inspect relevant project files and compare actual behavior with the requirements, acceptance criteria, plan decisions, and constitution. Check even completed tasks: checked boxes alone are not evidence. Report missing, partial, contradictory, or unrequested work with its source and code evidence. Do not infer new feature scope.

If there are actionable findings, append a new `## Phase N: Convergence` section to `$TASKS_PATH`, choosing the next phase number. Add one unchecked, actionable task per finding with its source and relevant paths. Continue existing `T` IDs after the highest ID, or start at `T001`. Do not modify existing tasks, the spec, plan, application code, or checklists.

Set `stage: "converge"`. Report how many tasks were added and offer **Implement remaining tasks now** or **Stop here**. On Implement, load the Implement phase; on Stop, end so the user can resume. After implementation, offer Converge again.

If there are no actionable findings, leave `$TASKS_PATH` unchanged, set `stage: "done"`. Report convergence and recommend review and tests before the user commits or pushes.
