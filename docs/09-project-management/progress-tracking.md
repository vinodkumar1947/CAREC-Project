# Progress tracking

The [website](https://carec.vinodtech.com/) reads `overall_percent` from
[status.json](../../evaluation/status.json) on main when opened and every 15 minutes.
GitHub may cache the file briefly.

## Complete work

Close a scored issue as **Completed** or merge a PR into main using
`Closes #123` with the actual issue number. For partial work use `Refs #123`.
A PR earns credit only through completed issues. Multiple PRs closing the same
issue earn its points once. A PR closing several scored issues earns each once.
Reopening removes credit. Duplicate and not-planned closures earn zero.

## Assign points

Edit [issue-points.json](../../evaluation/issue-points.json) in a reviewed change.
Under the appropriate deliverable, map a CAREC issue number to positive whole
percentage points. Score independently accepted work only. Avoid assigning
points to both a parent and its subtasks. Issue numbers must be unique.
The baseline preserves the original five points (setup 3, safety 1, scenarios 1).
Do not reassign baseline work. Unallocated points are reserved for future evidence.
The deliverable weight limits the baseline plus all assigned points.

## Reconcile

The [workflow](../../.github/workflows/progress.yml) checks current issue states
after closures, reopenings, pushes to main and daily. Use Run workflow on main
to retry manually. It commits changed totals and the generated scorecard together.
If a tracked issue is deleted, transferred or inaccessible, review and remove or
replace the mapping before retrying. Failed reads leave the last published score intact.
For local checks run `python3 -B scripts/test_issue_progress.py`.
To preview a sync with authenticated GitHub CLI, run `python3 scripts/sync_issue_progress.py`
then `python3 scripts/generate_status.py`.

This measures accepted simulation and autonomy work. Physical safety and
validation still require separate evidence.
