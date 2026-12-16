# Contributing to CAREC

CAREC is simulation-first. Current contributions include virtual wheelchair models and sensors, ROS 2 software, safety scenarios, testing, research, documentation and the browser accessibility pilot. These tasks require no physical wheelchair.

Hardware, electronics, embedded firmware, mobile and cloud ideas are welcome as proposals. Discuss the scope in an issue before starting implementation. Physical integration is deferred and requires engineering evidence, independent safety review and maintainer approval. See the [roadmap](ROADMAP.md).

## Start here

For the software-only contributor pilot, follow [Start Here](docs/08-contributors/start-here.md). After this policy is merged, ready, unassigned S0/S1 pilot tasks may be started after a public claim without waiting for a private introduction. Dependencies must be merged first; S2/S3 work retains existing review requirements. See the [operating model](docs/08-contributors/pilot/operating-model.md).

For the regular contributor track, follow these steps.

1. Read the [vision](docs/01-project-overview/vision.md) and [safety philosophy](docs/06-safety/safety-philosophy.md). Cohort members begin with a [documentation practice PR](docs/contributors/FIRST_CONTRIBUTION.md).
2. Follow the [getting-started guide](docs/08-contributors/getting-started.md) to choose a task. Use your assignment or [browse ready, unassigned issues](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready+-label%3Ablocked+no%3Aassignee). Check recent comments and confirm the scope with the owner before starting unscoped work.
3. Branch from current `main`. For the shared practice exercise, follow its per-contributor naming instructions. For regular work, use the [approved Git workflow](docs/08-contributors/git-workflow.md). Ask the owner for the CARE ID if the issue lists only a GitHub number.
4. Run the [checks for your change](docs/08-contributors/getting-started.md#verify-your-change) and any additional checks named in your issue. Record commands, results and any checks you could not run.
5. Open one focused pull request against `main` using the [PR template](.github/PULL_REQUEST_TEMPLATE.md). Link the issue and respond to review on the same branch.

## Definition of done

- Acceptance criteria pass and evidence is attached.
- Behavior changes have tests; documentation and traceability are updated.
- Safety, privacy, security, accessibility, and compatibility impacts are declared.
- New dependencies and their licenses are disclosed.
- Relevant CI passes and an independent review is complete.
- Vinod Kumar reviews every commit and records the final decision for the current revision. New commits require another review before merge.

## Safety classifications

| Class | Examples | Minimum review |
|---|---|---|
| S0 | Documentation and formatting | Reviewer |
| S1 | Tooling, simulation assets, non-motion UI | Workstream reviewer |
| S2 | Perception, localization, planning, shared-control research | Reviewer plus scenario evidence |
| S3 | Safety supervisor, velocity output, firmware release, physical adapter | Safety Reviewer and Project Maintainer |

Community code may propose motion but may never bypass the safety supervisor or directly access physical motors. Physical adapters are disabled by default and owner-controlled. Do not include secrets, personal health information, identifiable participant data, private wheelchair bus captures, or unsafe occupied-testing instructions.

By submitting a contribution, you agree to license it under the repository’s MIT License while retaining copyright unless another signed agreement applies. Follow the [Code of Conduct](CODE_OF_CONDUCT.md) and [governance model](GOVERNANCE.md).
