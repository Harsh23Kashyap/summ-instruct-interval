# scripts

- `run_baseline.py`: CNN/DM Table 2 replay and the power check; writes `results/baseline/`.
- `run_extension.py`: the first sealed runner. It crashes on empty summaries (exit 1) and is kept as the first attempt.
- `run_extension_a1.py`: the runner under AMENDMENT-1.md; writes `results/extension-a1/result.json`.
- `wrap_extension_a1.py`: runs the amended runner with a receipt and progress log.

Each runner refuses to write over an existing result. To rerun, call its `main` with a new folder, for example `environment/.venv/bin/python -B -c "import runpy; runpy.run_path('scripts/run_extension_a1.py')['main']('$(mktemp -d)/a1')"` from the package folder.
