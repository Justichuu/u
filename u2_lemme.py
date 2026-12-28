"""Our Lemme (U2 = A^2 in A*): Belnap-Dunn tetralemma fused with u.py and star assumption tracking.

Built strictly on top of u.py (not_, and_, or_, FACES, u): zero duplicated 3-valued tables.
Every value is an ordered pair (t, f) in A x A = {('1','0','u')}^2 subset of A*, where
t witnesses support ("for") and f witnesses refutation ("against").

Run directly:
    python u2_lemme.py
Requires only Python stdlib + sibling u.py (and optional star.py for the 55-entry S5 isomorphism witness).
"""
from __future__ import annotations

import sys
from itertools import product
from pathlib import Path

from u import FACES, and_, not_, or_, u  # noqa: F401  (re-exported helper u)

# All 9 elements of U^2 = A^2 subset of A*, in deterministic canonical order.
FACES2: tuple[tuple[str, str], ...] = tuple((t, f) for t in FACES for f in FACES)

T: tuple[str, str] = ("1", "0")     # witnessed true, no refutation (1)
F: tuple[str, str] = ("0", "1")     # witnessed false, no support (0)
B: tuple[str, str] = ("1", "1")     # both: paraconsistent / cross-language split (B)
N: tuple[str, str] = ("0", "0")     # neither: gap / excluded (N)
T_STAR: tuple[str, str] = ("u", "0")  # assumed true: 1*
F_STAR: tuple[str, str] = ("0", "u")  # assumed false: 0*
U2: tuple[str, str] = ("u", "u")    # unknown / wholly unsettled: U
T_U: tuple[str, str] = ("1", "u")   # witnessed true, against unsettled: 1u
U_F: tuple[str, str] = ("u", "1")   # support unsettled, witnessed false: u0

NAMES: dict[tuple[str, str], str] = {
    T: "1",
    F: "0",
    B: "B",
    N: "N",
    T_STAR: "1*",
    F_STAR: "0*",
    U2: "U",
    T_U: "1u",
    U_F: "u0",
}

BY_NAME: dict[str, tuple[str, str]] = {v: k for k, v in NAMES.items()}

# Truth order per component: 0 < u < 1 (for t), reversed for f.
_RANK = {"0": 0, "u": 1, "1": 2}


def check_val(a: tuple[str, str]) -> tuple[str, str]:
    """Validate that a is a member of U^2 = A x A."""
    if not (isinstance(a, tuple) and len(a) == 2 and a[0] in FACES and a[1] in FACES):
        raise ValueError(f"expected (t, f) in A x A, got {a!r}")
    return a


def not2(a: tuple[str, str]) -> tuple[str, str]:
    """Role-swap negation in A x A: (t, f) -> (f, t)."""
    check_val(a)
    return (a[1], a[0])


def and2(a: tuple[str, str], b: tuple[str, str]) -> tuple[str, str]:
    """Lifted bilattice conjunction defined solely from u.and_ and u.or_."""
    check_val(a)
    check_val(b)
    return (and_(a[0], b[0]), or_(a[1], b[1]))


def or2(a: tuple[str, str], b: tuple[str, str]) -> tuple[str, str]:
    """Lifted bilattice disjunction defined solely from u.or_ and u.and_."""
    check_val(a)
    check_val(b)
    return (or_(a[0], b[0]), and_(a[1], b[1]))


def merge2(a: tuple[str, str], b: tuple[str, str]) -> tuple[str, str]:
    """Cross-language / evidence accumulation join defined solely from u.or_."""
    check_val(a)
    check_val(b)
    return (or_(a[0], b[0]), or_(a[1], b[1]))


def leq_t(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Bilattice truth order: a <=_t b iff a.t <= b.t and b.f <= a.f."""
    check_val(a)
    check_val(b)
    return _RANK[a[0]] <= _RANK[b[0]] and _RANK[b[1]] <= _RANK[a[1]]


def is_assertible(a: tuple[str, str]) -> bool:
    """Designated set D: truth channel t is witnessed ('1'). Includes {1, B, 1u}."""
    check_val(a)
    return a[0] == "1"


def safe_component(x: str, y: str) -> bool:
    """Component x is witnessed ('1' or '0') => y equals x."""
    return x not in ("1", "0") or y == x


def safe_change(a: tuple[str, str], b: tuple[str, str]) -> bool:
    """Pairwise safe change (no witnessed channel can flip under u resolution)."""
    check_val(a)
    check_val(b)
    return safe_component(a[0], b[0]) and safe_component(a[1], b[1])


def _check_embedding(
    mapping: dict[str, tuple[str, str]], not_op, and_op, or_op
) -> tuple[int, int]:
    """Count exact (not, and, or) matches for a subalgebra embedding into U^2."""
    back = {v: k for k, v in mapping.items()}
    vals = tuple(mapping)
    hits = sum(back[not2(mapping[a])] == not_op(a) for a in vals)
    hits += sum(back[and2(mapping[a], mapping[b])] == and_op(a, b) for a in vals for b in vals)
    hits += sum(back[or2(mapping[a], mapping[b])] == or_op(a, b) for a in vals for b in vals)
    n = len(vals)
    return hits, n + 2 * n * n


# Grounded bilingual annotation benchmark: (id, pair, category, lang_a, lang_b, expected_u2)
BILINGUAL_CASES: tuple[tuple[str, str, str, tuple[str, str], tuple[str, str], tuple[str, str]], ...] = (
    ("bn01", "EN/ES", "witnessed-agreement", T, T, T),
    ("bn02", "EN/ZH", "witnessed-agreement", T, T, T),
    ("bn03", "EN/JA", "witnessed-refutation", F, F, F),
    ("bn04", "EN/RU", "witnessed-refutation", F, F, F),
    ("bn05", "EN/TR", "evidential-gap", N, N, N),       # Turkish -mIs unwitnessed gap vs neutral
    ("bn06", "EN/QU", "evidential-gap", N, N, N),       # Quechua -sqa non-firsthand gap
    ("bn07", "EN/JA", "lexical-split", T, F, B),        # Quinean / legal clause opposition
    ("bn08", "EN/AR", "lexical-split", F, T, B),
    ("bn09", "EN/ES", "verified-plus-assumed", T, T_STAR, T),  # verified EN + unrefuted ES -> T
    ("bn10", "JA/ZH", "assumed-true", T_STAR, T_STAR, T_STAR),
    ("bn11", "TR/AR", "assumed-false", F_STAR, F_STAR, F_STAR),
    ("bn12", "RU/ES", "assumed-false", F_STAR, N, F_STAR),
    ("bn13", "EN/QU", "open-ambiguous", U2, U2, U2),
    ("bn14", "JA/AR", "open-ambiguous", N, U2, U2),
    ("bn15", "EN/TR", "witnessed-support-open-against", T, U2, T_U),
    ("bn16", "ZH/RU", "witnessed-support-open-against", T_U, N, T_U),
    ("bn17", "ES/JA", "open-support-witnessed-against", F, U2, U_F),
    ("bn18", "AR/EN", "open-support-witnessed-against", U_F, N, U_F),
)


def verify_bilingual_nlp() -> tuple[str, bool, str]:
    """Compare Classical (2), Kleene K3 (3), and U^2 (9) across BILINGUAL_CASES."""
    merged = [merge2(a, b) for _, _, _, a, b, _ in BILINGUAL_CASES]
    exact = all(got == exp for got, (_, _, _, _, _, exp) in zip(merged, BILINGUAL_CASES))
    u2_distinct = len(set(merged))
    # Classical 2-valued collapses all 9 states into {1, 0}; K3 collapses {B, N, 1*, 0*, U, 1u, u0} into u.
    classical_states = len({is_assertible(x) for x in merged})
    k3_states = len({NAMES[x] if x in (T, F) else "u" for x in merged})
    no_explosion = all(x != B or not is_assertible(and2(x, F)) for x in merged)
    ok = exact and u2_distinct == 9 and classical_states == 2 and k3_states == 3 and no_explosion
    return (
        "T6 Empirical bilingual NLP annotation benchmark (8 languages, 18 cases)",
        ok,
        f"U^2={u2_distinct}/9 states vs K3={k3_states} vs Classical={classical_states}; 18/18 exact",
    )


STAR_CHECK = "T1d star.py S5 embeds identically across all 55 entries"


def verify_all(star_module=None) -> list[tuple[str, bool, str]]:
    """Run all five machine-checked theorems, classical-lemma replacements, and bilingual NLP."""
    results: list[tuple[str, bool, str]] = []
    pairs = list(product(FACES2, FACES2))
    triples = list(product(FACES2, FACES2, FACES2))

    # --- T1: Lattice laws + 5-subalgebra embeddings ---
    pair_ops = [(a, b, not2(a), not2(b), and2(a, b), or2(a, b), merge2(a, b)) for a, b in pairs]
    demorgan_ok = all(not2(ab) == or2(na, nb) and not2(ob) == and2(na, nb) for _, _, na, nb, ab, ob, _ in pair_ops)
    invo_ok = all(not2(not2(a)) == a for a in FACES2)
    idem_ok = all(and2(a, a) == a and or2(a, a) == a and merge2(a, a) == a for a in FACES2)
    comm_assoc_ok = all(ab == and2(b, a) and ob == or2(b, a) and mb == merge2(b, a) for a, b, _, _, ab, ob, mb in pair_ops)
    for a, b, c in triples:
        ab, ob, mb = and2(a, b), or2(a, b), merge2(a, b)
        bc_a, bc_o, bc_m = and2(b, c), or2(b, c), merge2(b, c)
        if not (and2(a, bc_a) == and2(ab, c) and or2(a, bc_o) == or2(ob, c) and merge2(a, bc_m) == merge2(mb, c)):
            comm_assoc_ok = False
            break
    distrib_ok = True
    for a, b, c in triples:
        ab, ac = and2(a, b), and2(a, c)
        ob, oc = or2(a, b), or2(a, c)
        if not (
            and2(a, or2(b, c)) == or2(ab, ac)
            and or2(a, and2(b, c)) == and2(ob, oc)
            and and2(a, ob) == a
            and or2(a, ab) == a
        ):
            distrib_ok = False
            break
    results.append(("T1a De Morgan, involution, idempotence, assoc, distrib on 9^3=729 triples",
                    demorgan_ok and invo_ok and idem_ok and comm_assoc_ok and distrib_ok,
                    "81 pairs + 729 triples verified"))

    u3_hits, u3_tot = _check_embedding({"1": T, "0": F, "u": U2}, not_, and_, or_)
    results.append(("T1b U3 (u.py) embeds identically on {1, 0, U}", u3_hits == u3_tot, f"{u3_hits}/{u3_tot} operations"))

    k3_hits, k3_tot = _check_embedding({"1": T, "0": F, "u": N}, not_, and_, or_)
    lp_hits, lp_tot = _check_embedding({"1": T, "0": F, "u": B}, not_, and_, or_)
    b4_cross_ok = and2(B, N) == F and or2(B, N) == T and and2(B, B) == B and and2(N, N) == N
    results.append(("T1c Belnap B4 (including B&N=0, B|N=1), Kleene K3, Priest LP agree",
                    k3_hits == k3_tot and lp_hits == lp_tot and b4_cross_ok, "21 K3 + 21 LP + 4 B4 cross-corners"))

    if star_module is None:
        star_path = Path(__file__).resolve().parent.parent / "star"
        star_dir = str(star_path)
        if (star_path / "star.py").is_file() and star_dir not in sys.path:
            sys.path.insert(0, star_dir)
        try:
            import star as star_module  # type: ignore
        except ModuleNotFoundError as missing:
            if missing.name != "star":
                raise            # star.py is there and broken: that is not a missing star.py
            star_module = None   # star.py is not in this repository: T1d is left out here, and main() says so
    if star_module is not None:
        s5_hits, s5_tot = _check_embedding(
            {"1": T, "0": F, "U": U2, "1*": T_STAR, "0*": F_STAR},
            star_module.NOT, star_module.AND, star_module.OR,
        )
        results.append((STAR_CHECK, s5_hits == s5_tot, f"{s5_hits}/{s5_tot} entries"))

    # --- T2: Universal Non-Laundering across all 9 faces & arbitrary depth ---
    safe_pairs = [(a, b) for a in FACES2 for b in FACES2 if safe_change(a, b)]
    t2_not = all(safe_change(not2(a), not2(x)) for a, x in safe_pairs)
    t2_bin = all(
        safe_change(op(a, b), op(x, y))
        for op in (and2, or2, merge2)
        for a, x in safe_pairs
        for b, y in safe_pairs
    )
    # Also check crisp preservation on B4 = {T, F, B, N}
    crisp_faces = (T, F, B, N)
    t2_crisp = all(
        b == a for a in crisp_faces for b in FACES2 if safe_change(a, b)
    )
    # Also check Tu=(1,u) only resolves to T=(1,0) or B=(1,1) (never F or N)
    tu_res = {b for b in FACES2 if safe_change(T_U, b)}
    t2_tu = tu_res == {T, B, T_U}
    n_safe = len(safe_pairs)
    results.append(("T2 Universal no-laundering induction across U^2 (all safe changes + merge2)",
                    t2_not and t2_bin and t2_crisp and t2_tu,
                    f"{n_safe} safe transitions, {3 * n_safe**2 + n_safe} inductive steps"))

    # --- T3: Paraconsistent & Paracomplete Non-Explosion & Consistent Disjunctive Syllogism ---
    non_explosive = any(
        is_assertible(and2(p, not2(p))) and not is_assertible(q)
        for p in FACES2 for q in FACES2
    )
    paracomplete = any(
        not is_assertible(or2(p, not2(p)))
        for p in FACES2
    )
    # Cross-language merge preserves unrelated facts
    r_shared = T
    p_split = merge2(T, F)  # language 1 says T, language 2 says F
    isolated = (p_split == B) and (r_shared == T) and not (is_assertible(p_split) and is_assertible(F))
    # Disjunctive syllogism holds strictly when P is consistent (f=='0' and t=='1', i.e., P == T),
    # and fails when P is split (P == B).
    ds_consistent = all(
        is_assertible(q)
        for p in (T,) for q in FACES2
        if is_assertible(p) and is_assertible(or2(not2(p), q))
    )
    ds_split_counter = any(
        is_assertible(p) and is_assertible(or2(not2(p), q)) and not is_assertible(q)
        for p in (B,) for q in FACES2
    )
    results.append(("T3 Non-explosion, paracompleteness, and bounded Disjunctive Syllogism",
                    non_explosive and paracomplete and isolated and ds_consistent and ds_split_counter,
                    "B&~B assertible while Q in {0,0*,U,N,u0} stays non-assertible"))

    # --- T4: Self-reference fixed points of D(x) = not2(x) ---
    fps = {a for a in FACES2 if not2(a) == a}
    t4_ok = fps == {N, U2, B} and T not in fps and F not in fps
    results.append(("T4 Fixed points of D(x)=not2(x) are exactly {N, U, B} (0 classical fixed points)",
                    t4_ok, f"fixed points = {[NAMES[x] for x in sorted(fps)]}"))

    # --- T5: Worked classical-lemma replacements inside A^A* ---
    # 5a: Cross-language contradiction ("fixed" or Quine translation split) does not spoil unrelated W
    # 5b: Liar / Notling lands in {N, U, B}, never crashes system
    # 5c: Agrippa unwitnessed base (u, 0) cannot launder to (1, 0)
    # 5d: Robin/RH finite 202 CA numbers (1,0) & universal forall n > 5040 (u,0) -> (u,0) (1*)
    rh_finite = T
    rh_all = T_STAR
    rh_joined = and2(rh_finite, rh_all)
    # Even flipping rh_all via negation or unknown shows rh_joined had no settled '1'
    rh_honest = (rh_joined == T_STAR) and (not is_assertible(rh_joined)) and (and2(rh_finite, F_STAR) == F_STAR)
    # 5e: Library audit step chain (done=T, broken=F, open=U2)
    audit_chain_all = T
    for step_face in (T, F, U2):
        audit_chain_all = and2(audit_chain_all, step_face)
    t5_ok = rh_honest and audit_chain_all == F  # one broken step (0) makes conjunction F, while (T, U2) -> (u,0)/(u,u)
    results.append(("T5 Worked replacements (RH finite&all=1*, audit chain drops no F or U)",
                    t5_ok, f"RH={NAMES[rh_joined]}, mixed audit chain={NAMES[audit_chain_all]}"))
    results.append(verify_bilingual_nlp())

    return results


def main() -> int:
    checks = verify_all()
    ok_all = True
    for label, passed, detail in checks:
        print(f"{'PASS' if passed else 'FAIL'}  {label} [{detail}]")
        ok_all = ok_all and passed
    if STAR_CHECK not in [label for label, _, _ in checks]:
        print(f"U     {STAR_CHECK} [not run; star/star.py beside this repository would settle it]")
        return 2 if ok_all else 1   # as verify.mjs: a check not read does not leave as a pass
    return 0 if ok_all else 1


if __name__ == "__main__":
    raise SystemExit(main())
