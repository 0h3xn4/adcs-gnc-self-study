"""Source-audit regressions for Module 8 (findings SRC-M08-01 to SRC-M08-09)."""

from pathlib import Path

import matplotlib

matplotlib.use("Agg")

import matplotlib.pyplot as plt  # noqa: E402
import numpy as np  # noqa: E402

from gnclab import viz_m08  # noqa: E402
from gnclab.content import m08  # noqa: E402
from gnclab.content.checks import m08 as checks_m08  # noqa: E402

ROOT = Path(__file__).resolve().parents[1]


def _read(*parts: str) -> str:
    """File text with each run of whitespace (line breaks too) made one space."""
    return " ".join(ROOT.joinpath(*parts).read_text(encoding="utf-8").split())


def _question(qid: str):
    return next(q for q in m08.INTERVIEW if q.id == qid)


def test_i01_compares_transfers_to_the_same_final_orbit():
    """SRC-M08-01: Vallado Ex. 6-1 (to 6.61 ER) and Ex. 6-2 (to 60 ER) are different
    transfers. The Hohmann numbers in i01 must be for 1.03 -> 60 ER (Vallado Eq. 6-5)."""
    text = " ".join(_question("m08.i01").key_points)
    assert "Examples 6-1, 6-2" not in text
    assert "3.935" not in text
    mu, re_ = 398600.4418, 6378.137                 # Vallado inside back cover
    r1, r2 = 1.03 * re_, 60.0 * re_
    at = (r1 + r2) / 2
    dv = (np.sqrt(mu * (2 / r1 - 1 / at)) - np.sqrt(mu / r1)
          + np.sqrt(mu / r2) - np.sqrt(mu * (2 / r2 - 1 / at)))
    tof_h = np.pi * np.sqrt(at ** 3 / mu) / 3600
    assert f"{dv:.2f} " in text                      # 3.97 km/s
    assert f"{tof_h:.0f} h" in text                  # 119 h
    assert "594 h" in text and "3.90 " in text       # Vallado Ex. 6-2, p. 328


def _plotted_curves(monkeypatch):
    monkeypatch.setattr(plt, "show", lambda *a, **k: None)
    viz_m08.transfer_compare()
    ax = plt.gcf().axes[0]
    lines = {ln.get_label(): ln.get_data() for ln in ax.get_lines()}
    title = ax.get_title()
    plt.close("all")
    return lines, title


def test_transfer_plot_text_matches_what_is_plotted(monkeypatch):
    """SRC-M08-02: no plotted bi-elliptic curve crosses the Hohmann curve at 11.94
    or 15.58. The crossings lie above 11.94 and move down towards it as rb grows."""
    lines, title = _plotted_curves(monkeypatch)
    assert "read the crossings" not in title
    R, hoh = lines["Hohmann"]
    R, hoh = np.asarray(R), np.asarray(hoh)
    crossings = []
    for rb in (40, 100, 400):
        _, bi = lines[f"bi-elliptic, rb = {rb} r1"]
        d = np.asarray(bi) - hoh
        k = np.nonzero((d[:-1] > 0) & (d[1:] <= 0))[0][0]
        crossings.append(R[k] - d[k] * (R[k + 1] - R[k]) / (d[k + 1] - d[k]))
    assert all(c > 11.94 + 0.05 for c in crossings)
    assert crossings[0] > crossings[1] > crossings[2]
    assert R[np.argmax(hoh)] == np.clip(R[np.argmax(hoh)], 15.3, 15.9)   # Eq. 6-6 peak
    l1 = _read("lessons", "m08", "L1_impulsive_manoeuvres.md")
    assert "Find the two crossings quoted above" not in l1
    assert "You will find these crossings in the plot below" not in l1


def test_section_and_page_references():
    """SRC-M08-03, -05, -09, -04: citation locations checked against Vallado."""
    l5 = _read("lessons", "m08", "L5_relative_motion_mc.md")
    assert "§8.6.4, p. 591" not in l5 and "§8.6.5, p. 591" in l5
    l3 = _read("lessons", "m08", "L3_initial_od.md")
    assert "Algorithm 52, pp. 442–443" in l3
    l1 = _read("lessons", "m08", "L1_impulsive_manoeuvres.md")
    assert "Eq. 6-31" in l1
    l4 = _read("lessons", "m08", "L4_batch_od.md")
    assert "§10.8.5–10.8.6)" not in l4 and "pp. 827–828" in l4
    i09 = " ".join(_question("m08.i09").key_points)
    assert "p. 825" in i09 and "pp. 827-828" in i09


def test_grader_wording():
    """SRC-M08-06, -07: RIC is not the course LVLH; no unnamed 'published values'."""
    l5 = _read("graders", "m08", "test_l5_relative_mc.py")
    assert "LVLH/Hill here" not in l5 and "not the course LVLH" in l5
    assert "published values" not in _read("graders", "m08", "test_l2_lambert.py")


def test_navigation_error_statement_is_traceable():
    """SRC-M08-08: the C7 navigation-error statement has a source in lesson L5 and i11."""
    c7 = next(c for c in checks_m08.CHECKS if c.id == "m08.C7")
    assert any("Navigation" in s for _key, s in c7.statements)
    l5 = _read("lessons", "m08", "L5_relative_motion_mc.md")
    assert "Navigation errors" in l5 and "TM-78668, p. 9" in l5 and "§2, p. 9" in l5
    i11 = " ".join(_question("m08.i11").key_points)
    assert "TM-78668, p. 9" in i11 and "§2, p. 9" in i11
