# Getting Started

Status: Draft
Owner: Documentation Workstream
Last Updated: 2026-12-15
Related Issues: CARE-043, CARE-044
Related ADRs: ADR-0001, ADR-0002

Start with [the contributor entry page](start-here.md) to try the browser pilot and choose a track. Watch the [simulation demo](../../README.md#simulation-demo) to see what runs today. You can contribute without a wheelchair, a GPU or prior ROS experience.

## Choose a contribution

| Path | Useful skills or tools | First step |
|---|---|---|
| Cohort onboarding | GitHub and Markdown | Follow the [practice PR exercise](../contributors/FIRST_CONTRIBUTION.md) and post your own subtask comment on [#15](https://github.com/vinodkumar1947/CAREC-Project/issues/15). |
| Setup testing | Docker, VS Code Dev Containers and a terminal | Check the [Ubuntu 24.04](https://github.com/vinodkumar1947/CAREC-Project/issues/34) or [macOS](https://github.com/vinodkumar1947/CAREC-Project/issues/36) checklist. Record versions, successful checks and blockers separately. |
| Accessibility feedback | Experience using, supporting or evaluating mobility tools | Review the [demo and text description](../../README.md#simulation-demo). Use the [issue forms](https://github.com/vinodkumar1947/CAREC-Project/issues/new/choose) to describe a barrier and the change that would help. Omit personal and health information. |
| Simulation development | ROS 2 Jazzy, Python or C++, and colcon | Read the [workspace task](https://github.com/vinodkumar1947/CAREC-Project/issues/20) and its prerequisites. This is an intermediate task. |

## Find and claim work

For pilot tasks, follow the [public claim policy](start-here.md#take-a-task-and-submit-your-change) once approved. Check the [pilot backlog](pilot/backlog.md) for dependencies before claiming a task.

[Ready first issues](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready+-label%3Ablocked+no%3Aassignee+label%3A%22good+first+issue%22) · [All ready, unassigned issues](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready+-label%3Ablocked+no%3Aassignee) · [Issue workflow](issue-workflow.md)

These searches exclude blocked work. Examples above may already be taken or closed. Check the assignee, latest comments and acceptance criteria before starting. Look for `no-hardware` if you want a software-only task. If the list is empty, use the [issue forms](https://github.com/vinodkumar1947/CAREC-Project/issues/new/choose) to propose a small change and agree on scope with the maintainer.

For an individual task, leave a comment like this on the issue.

> I can test the setup on an Apple Silicon Mac. I’ll record the container build, unit test results and any display problems. Is anyone already covering this configuration?

For the shared onboarding exercise, use your own comment thread and reference the tracker with `Refs #15` in your PR so it stays open for others.

## Browser pilot

Open `pilot/index.html` in a desktop browser, or serve the pilot from the repository root:

```bash
python3 scripts/contributor_check.py --track pilot
python3 -m http.server 8000 --bind 127.0.0.1 --directory pilot
```

Open `http://127.0.0.1:8000`. This needs no Python packages, ROS, Docker, account, or API key. On Windows use `py -3` in place of `python3`.

## Portable Python reference tests

Requires Git and Python 3.10+ with virtual-environment support. From the checkout root on macOS/Linux:

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements-dev.txt
python scripts/contributor_check.py --track python
python -m pytest tests/unit -v
```

Windows PowerShell:

```powershell
py -3 -m venv .venv
.\.venv\Scripts\Activate.ps1
python -m pip install -r requirements-dev.txt
python scripts/contributor_check.py --track python
python -m pytest tests/unit -v
```

If activation is restricted, use `.venv\Scripts\python.exe` directly for the last three commands. The reference tests do not launch Gazebo or establish physical-wheelchair safety.

## ROS simulation engineering

Follow [Development Environment](development-environment.md). The ROS container is a separate track, not a prerequisite for the browser pilot. Existing platform validation issues remain open until evidence is provided.

Check ROS prerequisites inside the development container with `python3 scripts/contributor_check.py --track ros`. This checks for ROS 2 and colcon. A simulator run requires separate evidence.

## Verify your change

- **Documentation** — Preview your Markdown and run `python3 scripts/check_markdown_links.py` from the repository root. If you edited on GitHub, check the Project Quality results on your PR.
- **Python tests** — Follow the [quick start](../../README.md#quick-start) or open the [Dev Container](development-environment.md#verification). Run `./scripts/bootstrap.sh --check` and `python3 -m pytest tests/unit -v`. The suite includes the forward-obstacle stop test. If an older setup checklist names a separate obstacle test file, use the unit suite and note the substitution in your results.
- **ROS 2 work** — Follow the [development environment guide](development-environment.md) and run the build and tests required by the issue. Report any unavailable simulator or display checks separately.

Pilot JavaScript contributors also run:

```bash
node --test tests/pilot/review.test.cjs
```

Follow [Start Here](start-here.md) for task claiming, public questions, review routing, and troubleshooting. Never submit participant footage, private notes, or credentials as test evidence.

## Submit for review

Fork the repository if you lack write access. Branch from the latest `main` and follow the [contribution guidelines](../../CONTRIBUTING.md#start-here). Push to your fork or project branch and open a PR against `vinodkumar1947/CAREC-Project` on `main`. Include the issue link, evidence for each acceptance criterion and the safety classification. Remove private information from screenshots and logs. Respond to feedback on the same branch and check the [review requirements](pull-request-process.md).
