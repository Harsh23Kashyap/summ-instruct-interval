"""Baseline replay of Table 2 on the CNN/DM development slice, plus the discriminating-power check."""
import json
import math
import os
import sys
import time

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "..", "..", "toolkit")]

import numpy as np  # noqa: E402
from prt import integrity  # noqa: E402
import summeval_replay as sr  # noqa: E402

PRECISION_FLOOR = 0.25  # target 95% half-width of D, Likert points


def main(out_dir=os.path.join(PKG, "results", "baseline")):
    rows = sr.load()
    means = sr.setting_means(rows, "cnndm")
    cells = sr.compare_reported(means, sr.REPORTED["cnndm"])
    off = [c for c in cells if not c["match"]]
    ordering = {s: means[sr.INSTRUCT_0SHOT[s]][2] > means[sr.PLAIN_0SHOT[s]][2] for s in sr.SIZES}
    replay = {"dataset": "cnndm", "input_sha256": sr.DATA_SHA256, "cells": cells, "n_cells": len(cells),
              "n_match": len(cells) - len(off), "max_abs_diff": max(c["abs_diff"] for c in cells),
              "ordering_instruct_above_plain_relevance": ordering}

    models = list(sr.PLAIN_0SHOT.values()) + list(sr.INSTRUCT_0SHOT.values())
    keys, scores = sr.article_matrix(rows, "cnndm", models)
    d, gaps, size_gap = sr.contrast_d(scores)
    boot = sr.bootstrap(scores, len(keys))
    half = (boot["D"][1] - boot["D"][0]) / 2
    n_min = min(100, max(10, 10 * math.ceil(len(keys) * (half / PRECISION_FLOOR) ** 2 / 10)))
    power = {"dataset": "cnndm (development slice)", "n_articles": len(keys), "D": d,
             "gaps": gaps, "size_gap": size_gap, "bootstrap": boot, "half_width_D": half,
             "precision_floor": PRECISION_FLOOR, "n_min_by_sqrt_scaling": n_min,
             "resolves_at_n100": bool(boot["D"][0] > 0 or boot["D"][1] < 0),
             "paper_ordering_shown": bool(all(g > 0 for g in gaps.values()))}

    for name, obj in (("replay.json", replay), ("power.json", power)):
        with integrity.open_new(os.path.join(out_dir, name)) as f:
            json.dump(obj, f, indent=1, default=float)
    integrity.append_progress(os.path.join(out_dir, "progress.jsonl"),
                              {"t": time.strftime("%Y-%m-%dT%H:%M:%S"), "event": "done",
                               "n_match": replay["n_match"], "n_cells": replay["n_cells"]})
    print(json.dumps({"n_match": replay["n_match"], "n_cells": len(cells), "max_abs_diff": replay["max_abs_diff"],
                      "off": off, "ordering": ordering, "D": d, "D_ci": boot["D"], "gaps": gaps,
                      "size_gap": size_gap, "half_width": half, "n_min": n_min}, indent=1, default=float))


if __name__ == "__main__":
    main()
