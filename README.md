# CAREC

CAREC is an open-source project developing wheelchair assistance and indoor navigation in simulation.

**Phase 0 · Simulation only.** All current development and testing run in software. Contributors need a computer and no wheelchair hardware. Simulation results apply to the virtual model.

## Try it

Run the Python reference simulator’s safety tests in a Linux, macOS, or Windows WSL shell:

```bash
git clone https://github.com/vinodkumar1947/CAREC-Project.git
cd CAREC-Project
python3 -m venv ../carec-venv
source ../carec-venv/bin/activate
python -m pip install pytest
python -m pytest tests/unit -q
```

## Contribute

1. Pick a [ready issue](https://github.com/vinodkumar1947/CAREC-Project/issues?q=is%3Aissue+is%3Aopen+label%3Aready) and comment to coordinate.
2. Follow the [contribution guide](CONTRIBUTING.md) and open a pull request with your test results.

**Technical maintainer and requirements owner** · [Vinod Kumar](https://github.com/vinodkumar1947)

[Roadmap](ROADMAP.md) · [Project status](docs/status/PROJECT_SCORECARD.md) · [Architecture](docs/03-system-architecture/README.md) · [Documentation](docs/README.md) · [License](LICENSE)

GitHub `main` is the source of truth for technical documentation and status. [Published docs hosted by GitBook](https://carec.gitbook.io/carec-docs)
