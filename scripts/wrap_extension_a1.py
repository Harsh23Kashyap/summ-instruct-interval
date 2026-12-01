"""Runs run_extension_a1.py once under a gzip receipt and logs start and end to progress JSONL."""
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path.insert(0, os.path.join(PKG, "..", "..", "toolkit"))

from prt import integrity  # noqa: E402

OUT = os.path.join(PKG, "results", "extension-a1")
DATA = os.path.normpath(os.path.join(PKG, "..", "..", "cache", "repos", "benchmark_llm_summarization",
                                     "likert_evaluation_results.json"))


def main():
    os.makedirs(OUT, exist_ok=True)
    cmd = ["environment/.venv/bin/python", "scripts/run_extension_a1.py"]
    progress = os.path.join(OUT, "progress.jsonl")
    integrity.append_progress(progress, {"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": "start", "cmd": " ".join(cmd)})
    rec = integrity.run_with_receipt(cmd, os.path.join(OUT, "receipt-extension-a1.json.gz"), cwd=PKG,
                                     timeout=300, inputs=(DATA,))
    integrity.append_progress(progress, {"t": time.strftime("%Y-%m-%dT%H:%M:%S%z"), "event": "receipt",
                                         "returncode": rec["returncode"], "seconds": rec["seconds"]})
    sys.stdout.write(rec["stdout"])
    sys.stderr.write(rec["stderr"])
    sys.exit(rec["returncode"] if rec["returncode"] is not None else 124)


if __name__ == "__main__":
    main()
