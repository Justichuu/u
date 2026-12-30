"""Planted-fault mutation checks for u2_lemme.py (CHAU witness).

Introduces six deliberate defects into U^2 = A^2 and verifies that u2_lemme.verify_all()
catches all 6 of 6 (0 silent passes). Run: python mutate_u2_lemme.py
"""
from __future__ import annotations

import u2_lemme as base

_ORIG_AND2 = base.and2
_ORIG_MERGE2 = base.merge2
_ORIG_NOT2 = base.not2
_ORIG_ASSERTIBLE = base.is_assertible


def check_mutants() -> list[tuple[str, bool, str]]:
    # Fault 1: Launder assumed T*=(u,0) into witnessed T=(1,0) inside and2.
    def m1_and(a, b):
        if a == base.T_STAR and b == base.T:
            return base.T
        return _ORIG_AND2(a, b)

    # Fault 2: Swap B&N corner so B&N gives B instead of F.
    def m2_and(a, b):
        if {a, b} == {base.B, base.N}:
            return base.B
        return _ORIG_AND2(a, b)

    # Fault 3: Break negation role swap (not2 drops swap).
    def m3_not(a):
        base.check_val(a)
        return a

    # Fault 4: Allow explosion (every value treated as assertible).
    def m4_assertible(a):
        base.check_val(a)
        return True

    # Fault 5: Collapse 1u into F inside and2.
    def m5_and(a, b):
        if base.T_U in (a, b):
            return base.F
        return _ORIG_AND2(a, b)

    # Fault 6: Drop refutation channel inside merge2 (erases contradiction across languages).
    def m6_merge(a, b):
        return (base.or_(a[0], b[0]), "0")

    cases = [
        ("1. launder T* & T -> T in and2", {"and2": m1_and}),
        ("2. break B & N = F tetralemma corner", {"and2": m2_and}),
        ("3. identity negation (not2(a) = a)", {"not2": m3_not}),
        ("4. vacuous assertibility (explosion)", {"is_assertible": m4_assertible}),
        ("5. collapse 1u into F in and2", {"and2": m5_and}),
        ("6. erase refutation channel in merge2", {"merge2": m6_merge}),
    ]

    mutants = []
    for label, patches in cases:
        saved = {k: getattr(base, k) for k in patches}
        try:
            for k, fn in patches.items():
                setattr(base, k, fn)
            rows = base.verify_all()
            failed = [name for name, ok, _ in rows if ok is False]   # an unmeasured row (None) catches nothing
            n_failed = len(failed)
            mutants.append((label, n_failed > 0, f"caught by {n_failed} check(s): {failed[0] if failed else 'NONE'}"))
        finally:
            for k, fn in saved.items():
                setattr(base, k, fn)
    return mutants


def main() -> int:
    rows = check_mutants()
    for label, caught, detail in rows:
        print(f"{'CAUGHT' if caught else 'MISSED'}  {label} -> {detail}")
    return 0 if all(c for _, c, _ in rows) else 1


if __name__ == "__main__":
    raise SystemExit(main())
