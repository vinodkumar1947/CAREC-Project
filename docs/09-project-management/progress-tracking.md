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

## Issue labels

The sync workflow maintains one numeric label (for example, `points: 2`) on
each estimated issue, including after closure. This shows the estimate before
category caps. To change it, adjust the difficulty or the manual allocation.
Editing the numeric label directly only lasts until the next sync.

## Automatic estimates

For new issues after #59, use the normal Track and Difficulty fields. The workflow
records estimates in [automatic-points.json](../../evaluation/automatic-points.json).
Good first issue, beginner or unspecified gets 1 point, intermediate 2, advanced 3.
The December 16 backfill covers #15, #41, #42 and #53–58. Older closed work
is excluded. Difficulty and workstream labels override the backfill defaults.
For #53, credit covers the starter and onboarding only. The follow-up features
in #54–58 have separate acceptance criteria.

Opening an issue earns nothing. Completed work adds its estimate up to the category
limit. Estimates can exceed the remaining budget. The score never exceeds 100%.

A workstream label takes precedence over the form, then title keywords are a fallback.
See [track mappings](../../scripts/issue_allocations.py). For example, use
`workstream:navigation` and `difficulty:advanced` for 3 navigation points.
A null deliverable means the estimate is unscored until a matching track is supplied.
To exclude a parent task or duplicate, apply `progress:skip`. Issues from external
reporters need the maintainer label `progress:approved`. Edits and label changes
recalculate estimates even after closure. Only category, number and points are stored.

## Optional overrides

Edit [issue-points.json](../../evaluation/issue-points.json) in a reviewed change.
Under the appropriate deliverable, map a CAREC issue number to positive whole
percentage points. Score independently accepted work only. Avoid assigning
points to both a parent and its subtasks. Issue numbers must be unique.
The baseline preserves the original five points (setup 3, safety 1, scenarios 1).
Do not reassign baseline work. Unallocated points are reserved for future evidence.
The deliverable weight limits the baseline plus all assigned points.

## Reconcile

The [workflow](../../.github/workflows/progress.yml) checks current issue states
after creation, edits, label changes, closures, reopenings, pushes to main and daily. Use Run workflow on main
to retry manually. It commits changed totals and the generated scorecard together.
If a tracked issue is deleted, transferred or inaccessible, review and remove or
replace the mapping before retrying. Failed reads leave the last published score intact.
For local checks run `python3 -B scripts/test_issue_progress.py`.
To preview a sync with authenticated GitHub CLI, run `python3 scripts/sync_issue_progress.py`
then `python3 scripts/generate_status.py`.

This measures accepted simulation and autonomy work. Physical safety and
validation still require separate evidence.
