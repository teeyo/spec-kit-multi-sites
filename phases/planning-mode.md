# Choose planning detail

This procedure is shared by setup and the planning-mode command. The caller holds the project workflow lock and must release it on every exit.

Run `.specify/extensions/multi-sites/scripts/config_migration.py --project-root <project-root>` before reading config state. Report migration errors and stop.

Read `.specify/extensions/multi-sites/multi-sites-config.yml`. If it does not exist, stop and tell the user to run `/speckit.multi-sites.setup`. Report read or YAML parse errors and stop; the config must be a mapping.

Read `planning_mode`. If it is absent or blank, explain that the effective mode is `simple`. If it is `simple` or `complete`, show the current mode. For any other value or type, report the invalid value and ask the user to choose a valid mode or cancel; do not silently treat it as `simple`.

Use `vscode_askQuestions` to offer:

- **Simple** — compact Multi-Sites plans and phase-based tasks.
- **Complete** — native Spec Kit planning and task generation, including design artifacts and structured tasks.
- **Cancel** — leave the config unchanged.

On cancellation, stop without writing the config. Otherwise map the choice to `simple` or `complete` and persist it as the top-level `planning_mode`, preserving all other settings and feature entries. Report any write error and stop without reporting success. Set `$PLANNING_MODE` to the saved value and return to the caller.
