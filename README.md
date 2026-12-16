# CAREC engineering dashboard

GitHub Pages serves this branch directly. Open index.html in a browser for a local preview.

On each visit the dashboard reads evaluation/status.json from main and searches GitHub for open, unassigned issues with the ready label and without the blocked label. Each request has a dated fallback. The roadmap and architecture summaries are maintained by hand.

## Automated results

The Dashboard evidence workflow on main tests the Python reference model and refreshes evidence.json on gh-pages after a successful main run. Pull requests produce review artifacts only. The page fetches the JSON directly from GitHub and links to the run and tested revision. It can take a few minutes for caches to refresh. The embedded local run remains available when the feed cannot load. Check Actions for failures or rerun the workflow on main.

## Refresh the embedded fallback

Use separate checkouts of gh-pages and a clean, tested main revision. In gh-pages, refresh tasks.json with the public issue numbers and titles before regenerating data.js so its fallback date is accurate. From the main repository root, with the test dependencies installed and SITE pointing to the absolute gh-pages directory, run

```sh
python -m pytest tests/unit --junitxml=tests.xml && PYTHONPATH=. python "$SITE/replay.py"
```

Review the generated revision, labels, timings, thresholds and diagram against the model. Check all three scenarios with play, pause, seek and reset. Publish only the reviewed dashboard files to gh-pages. Keep the raw test report local.
