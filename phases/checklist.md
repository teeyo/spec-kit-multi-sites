# Checklist

Require `$SPEC_PATH` and `$PLAN_PATH`; if either is missing, report it and stop without advancing the stage. Read them and any established `.specify/memory/constitution.md`. If the focus is unclear, ask the user for one, such as accessibility, API, or a general requirements review.

Create a requirements-quality checklist in `$FEATURE_DIR/checklists/` using a short, safe lowercase filename such as `general.md` or `accessibility.md`. Write actionable questions about completeness, clarity, consistency, measurability, scenario coverage, and relevant constitution principles. These test requirements, not implementation. Number unchecked items `CHK001`, `CHK002`, etc.

If the chosen file exists, preserve its contents and append items after its highest existing `CHK` ID. Never overwrite `requirements.md` or existing items. Do not mark generated custom checklist items checked; their review belongs to the user.

Report the path and ask the user to review its items. Set `stage: "checklist"`. Go to the generic continue-or-stop prompt with next phase `Tasks`.
