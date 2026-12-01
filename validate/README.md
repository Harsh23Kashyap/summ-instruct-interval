# validate

`validate_extension.py` recomputes every number in `results/extension-a1/result.json` from the raw release file, PROTOCOL.md and AMENDMENT-1.md. It imports nothing from `src/` or `scripts/`. It also runs planted corruptions (reorder, score change, membership change, label flip) and checks that each one is rejected.

Run from the package folder: `environment/.venv/bin/python -B validate/validate_extension.py --seeds`. It writes `results/extension-a1-validation.json` and refuses to overwrite it.
