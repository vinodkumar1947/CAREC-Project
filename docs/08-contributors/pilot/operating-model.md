# Contributor pilot operating model

Status: Proposed with #53; takes effect only when merged. This supplements governance without appointing anyone or weakening S2/S3 review.

## Responsibilities

| Role | Responsibility | Current coverage |
|---|---|---|
| Product owner | User needs, requirements, priority, acceptance of product behavior | Vinod Kumar |
| Project Maintainer | Define interfaces, coordinate independent review and make the final decision on each commit | Vinod Kumar |
| Contributor | Implement one scoped task, attach verification, update docs | Open participation |
| Independent reviewer | Check implementation and evidence; not the PR author | Must be identified per PR before merge |
| CI | Repeat repository and contract checks | Workflows in `.github/workflows/` |

The Project Maintainer coordinates independent review. Automated checks cannot supply human approval. Review availability and turnaround depend on the assigned reviewers.

## Requirement to implementation

1. Product owner describes the user, trigger, desired behavior, non-goals, priority, and acceptance examples.
2. The Project Maintainer identifies interfaces, starting files, dependencies, verification steps and safety class.
3. A task becomes `ready` only when its dependencies are merged, a review route is named, and acceptance can be checked.
4. Contributor claims and implements the task publicly. For ready S0/S1 pilot tasks, no private introduction or repeated owner approval is required.
5. CI checks evidence; an independent reviewer reviews the PR. Unanswered design questions stay in the issue and become documentation when resolved.
6. Vinod Kumar reviews each commit, verifies the required independent reviews and records his final decision for the current head before merge. Only the project owner can designate a release or authorize physical integration.

## Self-service claims

For ready, unassigned S0/S1 pilot work, the first public claim can begin a small change immediately. Do not change other contributors' assignments. Maintainers resolve duplicate claims and update issue state. Post progress within seven days as a courtesy; after fourteen days without an update, a maintainer may ask whether the issue should be reopened for others. These are coordination guidelines, not an automated access mechanism.

## Definition of Ready

Each issue includes outcome, context, scope, starting files/interfaces, required skills, completed dependencies, checkable acceptance criteria, verification commands/manual checks, submission evidence, safety class, and review route. A dropdown saying Ready does not apply a GitHub label automatically; a maintainer applies the label only after checking the gate.

## Definition of Done

Acceptance evidence passes; relevant CI is green; limitations and docs are updated; an independent review is recorded; code is merged. Closing an issue or opening a PR alone is not completion. Do not auto-close the pilot epic until its two newcomer checks are recorded.

## Initial recruitment gate

- Reference demo and tests merged after independent review.
- Required repository checks pass, including resolution of [traceability blocker #59](https://github.com/vinodkumar1947/CAREC-Project/issues/59).
- Five small tasks with complete briefs and satisfied dependencies.
- Two newcomer walkthroughs using the evidence template.
- Public entry page matches the merged source; GitBook synchronization verified.
- Review route and known limitations visible.

For now, share the branch/PR as an early contributor preview. Do not describe it as a validated release.
