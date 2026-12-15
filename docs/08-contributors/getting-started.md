# Getting Started

Status: Draft
Owner: Documentation Workstream
Last Updated: 2026-08-23
Related Issues: CARE-043, CARE-044
Related ADRs: ADR-0001, ADR-0002

## Run the reference simulation tests

Use Git and Python 3.11 or later. Run these commands in a Linux, macOS, or Windows WSL shell from a directory where you can create a checkout:

```bash
git clone https://github.com/vinodkumar1947/CAREC-Project.git
cd CAREC-Project
./scripts/bootstrap.sh --check
python3 -m venv ../carec-venv
source ../carec-venv/bin/activate
python -m pip install pytest
python -m pytest tests/unit -v
```

These tests run the Python reference model. Use the [development environment guide](development-environment.md) for ROS 2 and Gazebo work.

## Pick a task

1. Read the [vision](../01-project-overview/vision.md), [safety philosophy](../06-safety/safety-philosophy.md), and [contribution policy](../../CONTRIBUTING.md).
2. Choose a [ready, hardware-free issue](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready+label%3Ano-hardware) with explicit acceptance criteria.
3. Comment on the issue to coordinate, fork the repository, and open a focused pull request from your fork. Include the test results requested in the issue.

**Technical maintainer and requirements owner:** Vinod Kumar ([`@vinodkumar1947`](https://github.com/vinodkumar1947)). Keep implementation questions and verification evidence on the issue or pull request.
