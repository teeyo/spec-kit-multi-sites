# Project workflow lock

Use this procedure for every Multi-Sites setup, specify, continue, or planning-mode run. It coordinates participating Multi-Sites sessions in the same project; it does not lock native Spec Kit commands or other tools.

1. Determine the project root and an available Python 3.9 or newer interpreter (`python3`, `python`, or `py -3`). If none is available, report the error and stop.
2. Run the installed extension's `scripts/workflow_lock.py acquire --project-root <project-root>`. Parse its JSON response and retain the returned token as `$LOCK_TOKEN`. If acquisition fails, report the error and stop before reading or writing workflow state; do not bypass the lock.
3. Keep the lock until the entire Multi-Sites run finishes, including any immediately chained phases. For a `specify` → `continue` handoff, pass the same `$LOCK_TOKEN`; do not acquire a second lock. Re-read feature state under the lock before acting.
4. On every normal exit, cancellation, pause, or handled error, run `scripts/workflow_lock.py release --project-root <project-root> --token <token>`. If release fails, report the error; never claim it was released. Do not release between immediately chained phases.

If the agent is terminated unexpectedly, the lock may remain. Tell the user to verify no Multi-Sites workflow is running before recovering it. The token is in `.specify/.multi-sites-workflow.lock/owner.json`; use the script's `release` action with that token. Never automatically break a lock based on elapsed time.
