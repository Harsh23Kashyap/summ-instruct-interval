import os
import sys

import numpy as np
import pytest

PKG = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
sys.path[:0] = [os.path.join(PKG, "src"), os.path.join(PKG, "scripts"), os.path.join(PKG, "..", "..", "toolkit")]

import summeval_replay as sr  # noqa: E402


def _rows(model, dataset, scores):
    return [{"model": model, "dataset": dataset, "article": f"art{i // 3}", "summary": "x.",
             "faithfulness": s, "coherence": s, "relevance": s} for i, s in enumerate(scores)]


def test_setting_means_and_compare():
    rows = _rows("reference", "cnndm", [1, 1, 0, 1, 1, 1])
    means = sr.setting_means(rows, "cnndm")
    assert means["reference"][0] == pytest.approx(5 / 6)
    cells = sr.compare_reported(means, {"reference": (0.83, 0.83, 0.90)})
    assert [c["match"] for c in cells] == [True, True, False]


def test_setting_means_rejects_missing_rating():
    with pytest.raises(ValueError):
        sr.setting_means(_rows("reference", "cnndm", [1, 1]), "cnndm")


def test_contrast_d_known_values():
    s = {sr.PLAIN_0SHOT[k]: np.array([1.0, 1.0]) for k in sr.SIZES}
    s.update({sr.INSTRUCT_0SHOT["350M"]: np.array([3.0, 3.0]), sr.INSTRUCT_0SHOT["6.7B"]: np.array([4.0, 4.0]),
              sr.INSTRUCT_0SHOT["175B"]: np.array([4.5, 4.5])})
    d, gaps, size_gap = sr.contrast_d(s)
    assert gaps["350M"] == 2.0 and size_gap == 1.5 and d == pytest.approx(0.5)
    boot = sr.bootstrap(s, 2, b=50)
    assert boot["D"] == [pytest.approx(0.5), pytest.approx(0.5)]


def test_sentence_count():
    assert sr.sentence_count("One sentence about Mr. Smith.") >= 1
    assert sr.sentence_count("First one. Second one.") == 2
    assert sr.sentence_count("No final stop") == 1


def test_cohort_rule_is_sorted_prefix():
    assert sr.first_n_articles(["c", "a", "b"], 2) == ["a", "b"]


def test_extension_refuses_without_seal(tmp_path, monkeypatch):
    import run_extension
    monkeypatch.setattr(run_extension, "PKG", str(tmp_path))
    with pytest.raises(SystemExit):
        run_extension.main(out_dir=str(tmp_path / "out"))


def test_open_new_refuses_overwrite(tmp_path):
    from prt import integrity
    p = tmp_path / "r.json"
    p.write_text("{}")
    with pytest.raises(FileExistsError):
        integrity.open_new(str(p))
