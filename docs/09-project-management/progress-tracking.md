# Progress tracking

The [website](https://carec.vinodtech.com/) reads `overall_percent` from
[status.json](../../evaluation/status.json) on main when opened and every 15 minutes.
GitHub may cache the file briefly.

## Review before publication

The [progress workflow](../../.github/workflows/progress.yml) reads GitHub issues and prepares a downloadable preview. It has read-only repository permissions. Only an approved change to `main` updates the published scorecard.

## Complete work

Close a scored issue as **Completed** or merge a PR into main using
`Closes #123` with the actual issue number. For partial work use `Refs #123`.
A PR earns credit only through completed issues. Multiple PRs closing the same
issue earn its points once. A PR closing several scored issues earns each once.
Reopening removes credit. Duplicate and not-planned closures earn zero.

## Issue labels

The preview suggests one numeric label (for example, `points: 2`) per estimated issue.
This shows the estimate before category caps. To change it, adjust the difficulty
or manual allocation. Review additions and removals in `labels.json` against the
current issue state. No labels are changed by the workflow. Running
`python3 scripts/sync_point_labels.py` also previews changes by default.
The explicit `--apply` option changes live labels and recomputes the list, so
review any intervening changes before using it.

## Automatic estimates

For new issues after #59, use the normal Track and Difficulty fields. The preview
proposes estimates in [automatic-points.json](../../evaluation/automatic-points.json).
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
recalculate estimates even after closure. The status snapshot also includes issue titles, completion and state.

## Optional overrides

Edit [issue-points.json](../../evaluation/issue-points.json) in a reviewed change.
Under the appropriate deliverable, map a CAREC issue number to positive whole
percentage points. Score independently accepted work only. Avoid assigning
points to both a parent and its subtasks. Issue numbers must be unique.
The baseline preserves the original five points (setup 3, safety 1, scenarios 1).
Do not reassign baseline work. Unallocated points are reserved for future evidence.
The deliverable weight limits the baseline plus all assigned points.

## Reconcile

When enabled, the preview runs after issue changes, pushes to main, a manual dispatch or the daily schedule. A failed read leaves the published score intact. Review deleted or transferred issues before retrying.

1. Download the `carec-progress-review` artifact from the selected run. Inspect `summary.md` and compare `base.txt` with the current main revision. Regenerate if the base or issue data changed.
2. Review `progress.patch` and `labels.json`. An empty patch means the tracked scorecard files are current. Label changes are a separate decision.
3. In a clean checkout of that base, check a nonempty patch with `git apply --check /path/to/progress.patch`. Inspect any proposed edits before applying them locally. Run `python3 -B scripts/test_issue_progress.py` and `python3 scripts/generate_status.py --check` on the proposed files.
4. Submit accepted changes for independent review and the maintainer's per-commit decision. The preview never pushes or merges.

## Dashboard evidence

The [dashboard workflow](../../.github/workflows/dashboard.yml) tests the Python model and uploads `evidence.json` as the `dashboard-evidence` artifact. It cannot publish to Pages. For publication, use a passing **main** run and verify its revision, run ID, test results and three replay traces. Review the proposed change to `gh-pages/evidence.json` separately and obtain maintainer approval for that revision. The dashboard keeps the existing feed until publication.

Simulation progress does not establish physical safety.
