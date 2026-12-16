# CAREC

**Open-source powered-wheelchair simulation and autonomy research**

[![Project quality on main](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/project-quality.yml/badge.svg?branch=main)](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/project-quality.yml)
[![Unit tests on main](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/test.yml/badge.svg?branch=main)](https://github.com/vinodkumar1947/CAREC-Project/actions/workflows/test.yml)
[![MIT license](https://img.shields.io/badge/license-MIT-167254)](LICENSE)
[![Python 3.11 in CI](https://img.shields.io/badge/Python%20CI-3.11-3776AB)](.github/workflows/test.yml)
[![ROS 2 target: Jazzy](https://img.shields.io/badge/ROS%202%20target-Jazzy-22314E)](#target-simulation-stack)
[![GitBook documentation](https://img.shields.io/badge/docs-GitBook-087F8C)](https://carec.gitbook.io/carec-docs)

[Start Here](docs/08-contributors/start-here.md) · [**Engineering dashboard**](https://vinodkumar1947.github.io/CAREC-Project/) · [Watch the demo](#simulation-demo) · [Quick start](#quick-start) · [Progress](#project-progress) · [Roadmap](ROADMAP.md) · [Contribute](#contributing) · [Project website](https://vinodtech.com/carec/)

How should a powered wheelchair respond when a sensor stops updating or an obstacle blocks the way? CAREC lets contributors explore these questions in a Python simulation and test how assistance can preserve the rider’s control.

> CAREC is research software. It is not a medical device or a validated wheelchair controller. Simulation results do not establish physical-wheelchair safety.

## Contributor pilot — no hardware required

[Start Here](docs/08-contributors/start-here.md) to try the browser-local accessibility review pilot, choose a task, and follow the contribution workflow. Sample findings are authored examples; automatic AI detection is not implemented. The pilot is a separate contribution entry point and does not replace the ROS 2 autonomy program. Status: proposed in [#53](https://github.com/vinodkumar1947/CAREC-Project/issues/53), pending independent review and two newcomer walkthroughs.

## Current milestone

CAREC follows a simulation-first development plan. The [roadmap](ROADMAP.md) retains future hardware and firmware phases subject to engineering readiness, safety review and maintainer approval. Earlier warning-device releases are in the [prototype archive](docs/archive/prototype-changelog.md).

**Phase 0 — Reference Safety Foundation.** The [Python reference model](autonomy_ws/carec_simulation/core.py) simulates motion and evaluates proposed commands. The [unit tests](tests/unit/test_reference_simulation.py) cover speed limits, obstacle stops, stale inputs, invalid localization, emergency-stop latching and repeatable motion.

**Next goal — [M0: CAREC Simulation Foundation](docs/09-project-management/milestones.md).** Integrate the model with ROS 2 and Gazebo, add an indoor world and simulated sensors, and demonstrate manual driving and stop behavior in a reproducible headless test. Shared control and autonomous navigation come later.

## Simulation demo

![The simulated wheelchair moves forward, stops for an obstacle, resumes when the path clears and stays stopped after the emergency button is released.](assets/readme/reference-demo.gif)

The requested speed stays at **0.50 m/s** throughout this 11-second run. When the simulated obstacle is **0.60 m** away, the supervisor commands zero speed. Motion resumes when the obstacle clears. After **3.20 m** of travel, the emergency stop latches. Releasing the button leaves the output at zero.

The [demo script](scripts/render_reference_demo.py) supplies synthetic sensor readings and draws the Python model’s position and speed. The model applies speed changes instantly and does not simulate physical braking. Each loop starts a fresh simulation.

<details>
<summary>Recreate the GIF</summary>

From the repository root with the quick-start virtual environment active, run the following commands. Only the renderer needs Pillow.

```bash
python3 -m pip install "Pillow>=10.1"
python3 -m scripts.render_reference_demo
```

</details>

<details>
<summary>Explore the project vision</summary>

![CAREC vision: a wheelchair user, family member, therapist, and a matching digital-twin simulation](assets/readme/carec-vision.png)

*Project vision. The illustration shows a future simulation environment.*

</details>

## Project progress

![Weighted progress by deliverable. The project scorecard below provides the same figures in a table.](assets/readme/project-progress.svg)

Each bar spans the points available for one deliverable. The filled portion shows how many points the project has earned toward the 100-point program total. A zero means no credit has been awarded yet.

[View the scorecard and supporting evidence](docs/status/PROJECT_SCORECARD.md) · [Review the roadmap](ROADMAP.md)

## Quick start

For the browser pilot, you can download a ZIP and open `pilot/index.html` locally. For the terminal instructions, use Git and Python 3.10 or later. CI uses Python 3.11. Neither track requires ROS 2, Gazebo or wheelchair hardware.

Use the default branch for merged work. To review an unpublished change, use the exact revision linked in its pull request.

```bash
git clone https://github.com/vinodkumar1947/CAREC-Project.git
cd CAREC-Project
```

### Browser pilot

```bash
python3 scripts/contributor_check.py --track pilot
python3 -m http.server 8000 --bind 127.0.0.1 --directory pilot
```

Open `http://127.0.0.1:8000`, confirm one observation and dismiss another. Check that two of three are reviewed. Stop the server with Ctrl+C.

### Python reference tests

From the repository root on Linux, macOS or WSL2, use a virtual environment with `venv` and `pip`. See [Getting Started](docs/08-contributors/getting-started.md) for Windows PowerShell and the separate ROS track.

```bash
./scripts/bootstrap.sh --check
python3 -m venv .venv
source .venv/bin/activate
python3 -m pip install -r requirements-dev.txt
python3 scripts/contributor_check.py --track python
python3 -m pytest tests/unit -v
```

Look for a passing test summary. If you open a new terminal, run `source .venv/bin/activate` from the repository root before rerunning the tests.

Then read [Getting Started](docs/08-contributors/getting-started.md), select a ready GitHub issue, create a branch, and submit a pull request. Do not commit feature work directly to `main`.

## Proposed architecture

```mermaid
flowchart TD
  U["User / caregiver intent"] --> UI["User-intent interface"]
  A["Autonomy / navigation"] --> PV["Proposed velocity"]
  UI --> ARB["Arbitration / shared control"]
  PV --> ARB
  S["Virtual sensors + localization health"] --> SS["Independent safety supervisor"]
  ARB --> SS
  E["Emergency stop / watchdog"] --> SS
  SS --> SV["Safety-approved velocity"]
  SV --> SIM["Simulation platform adapter"]
```

The simulator and future physical platform adapters must consume only safety-approved motion. Raw planner, AI, or user commands must never bypass the safety boundary.

## Target simulation stack

- Ubuntu 24.04 reference environment
- ROS 2 Jazzy
- Gazebo / `ros_gz` simulation
- RViz2
- Nav2 and standard ROS 2 localization/mapping tools
- Python and C++
- Docker / Dev Containers
- GitHub Actions
- deterministic evaluation and fault-injection scenarios

Physical wheelchair hardware is **not required** for the current milestone.

## Repository navigation

| Area | Purpose |
|---|---|
| [`pilot/`](pilot/README.md) | Browser-local accessibility review and manual observations |
| [`docs/`](docs/README.md) | Requirements, architecture, simulation, safety, testing, ADRs, and contributor guidance |
| [`autonomy_ws/`](autonomy_ws/README.md) | ROS 2 autonomy workspace and simulation foundation |
| [`simulation/`](simulation/README.md) | Simulator models, environments, sensors, scenarios, and tests |
| [`software/`](software/README.md) | ROS 2 navigation, perception, AI, fusion, and shared-control software |
| [`tests/`](tests/README.md) | Simulation and autonomy tests |
| [`hardware/`](hardware/README.md) | Future physical-integration boundary only; not part of current development milestone |
| [`.github/`](.github) | Issues, pull-request workflow, ownership, and CI |

## Project records

GitHub `main` is the engineering source of truth. GitHub Issues track execution. GitBook publishes approved documentation from `main`. README files link to canonical status rather than maintaining independent milestone claims. Discord is coordination-only and must link back to GitHub/GitBook records.

- [`evaluation/status.json`](evaluation/status.json) — machine-readable state
- [`docs/status/PROJECT_SCORECARD.md`](docs/status/PROJECT_SCORECARD.md) — human-readable status/evidence
- [`docs/11-decisions/`](docs/11-decisions/) — architecture decisions
- [GitHub Issues](https://github.com/vinodkumar1947/CAREC-Project/issues) — work execution
- [Published GitBook](https://carec.gitbook.io/carec-docs) — approved documentation

## Contributing

You can help with documentation, accessibility feedback, testing or robotics without a physical wheelchair. For cohort onboarding, start with a [practice pull request](https://github.com/vinodkumar1947/CAREC-Project/issues/15). You only need GitHub and Markdown for that exercise.

[Choose a contribution path](docs/08-contributors/getting-started.md) · [Ready first issues](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready+-label%3Ablocked+no%3Aassignee+label%3A%22good+first+issue%22) · [Contribution guidelines](CONTRIBUTING.md) · [Code of conduct](CODE_OF_CONDUCT.md)

## Supporters

CAREC's open-source engineering documentation is hosted with the support of **GitBook** through its Community program.
