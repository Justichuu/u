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
    here = (Path(u2_lemme.__file__).resolve().parent.parent / "star" / "star.py").is_file()
    assert not here or u2_lemme.STAR_CHECK in [label for label, _, _ in rows]
    assert len(rows) >= 8 + here
    assert all(passed for _, passed, _ in rows), [r for r in rows if not r[1]]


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
