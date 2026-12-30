"""Pytest suite for u2_lemme.py and mutate_u2_lemme.py inside U = A^A*."""
from __future__ import annotations

import sys
from pathlib import Path

HERE = str(Path(__file__).resolve().parent)
if HERE not in sys.path:
    sys.path.insert(0, HERE)

import mutate_u2_lemme  # noqa: E402
import u2_lemme  # noqa: E402


def test_all_five_theorems_hold():
    rows = u2_lemme.verify_all()
    assert len(rows) >= 9
    assert not [r for r in rows if r[1] is False]
    unmeasured = [r[0] for r in rows if r[1] is None]
    assert all(name.startswith("T1d ") for name in unmeasured), unmeasured   # only the optional star.py row may be u


def test_missing_star_is_unmeasured_not_passed(monkeypatch):
    monkeypatch.setitem(sys.modules, "star", None)   # import star now raises ImportError, as on a clone without ../star
    rows = {r[0][:3]: r for r in u2_lemme.verify_all()}
    assert rows["T1d"][1] is None and rows["T1d"][2].startswith("U:")
    assert u2_lemme.main() == 2


def test_bilingual_nlp_benchmark():
    label, ok, detail = u2_lemme.verify_bilingual_nlp()
    assert ok, (label, detail)
    assert len(u2_lemme.BILINGUAL_CASES) == 18


def test_six_planted_faults_are_all_caught():
    rows = mutate_u2_lemme.check_mutants()
    assert len(rows) == 6
    assert all(caught for _, caught, _ in rows), [r for r in rows if not r[1]]


def test_u2_builds_only_on_u_no_extra_table():
    # Ensure FACES2 has exact cardinality 9 = |A|^2 and all ops map A^2 -> A^2.
    assert len(u2_lemme.FACES2) == 9
    for a in u2_lemme.FACES2:
        assert u2_lemme.not2(a) in u2_lemme.FACES2
        for b in u2_lemme.FACES2:
            assert u2_lemme.and2(a, b) in u2_lemme.FACES2
            assert u2_lemme.or2(a, b) in u2_lemme.FACES2
            assert u2_lemme.merge2(a, b) in u2_lemme.FACES2
