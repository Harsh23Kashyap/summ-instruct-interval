# src

`summeval_replay.py` loads the released ratings (checks the file's sha256), builds per-setting means and per-article score matrices, and computes the contrast D, the per-size gains G_s, the size gap S and the article-clustered bootstrap. The scripts in `scripts/` and the tests in `tests/` import it; the validator in `validate/` does not.
