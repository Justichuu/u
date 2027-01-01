# Changelog

Every notable change to this project, newest first, written for the people who use it, not a list of commits.
Format: Keep a Changelog 2.0.0 (keepachangelog.com/en/2.0.0). Versions: ChuuVersion, tags invented in U's naming: up to 8 faces of 1, 0 and u with a dot (u.1.0u, 1u10.01uu).
Stages: experimental, staging (waiting for a Review yes), stable (HEAD at a version tag); manifests keep their formats.
A release moves everything under Unreleased to `## [VERSION] - YYYY-MM-DD`; empty sections are left out.
Each entry carries its tag: [W] witnessed, naming the run that showed it; [R] reasoned; [A] asserted.
Not checked says what was not, and the one thing that would settle it.

## [Unreleased]

### Added

- [W] 2026-12-17: `test/why-ports.test.mjs`, a seeded differential fuzz of `why.js` against `why.py` (3,000 formulas in `npm test`, 20,000 in CI; `U_FUZZ_SEED`, `U_FUZZ_N`), and `test/properties.test.mjs`, seeded property tests for u-bytes, U2, U5, U6, reasons, `canonical` and receipt chains. Against main the fuzz fails at once.
- [W] 2026-12-17: `tests/test_homunculi.py` for `homunculi.py`'s exit codes, and `--skip=RUNTIMES`, which the table names on its last line.
- [R] 2026-12-17: CI jobs `python` (pytest and `mutate_u2_lemme.py`, Python 3.10 and 3.14, three OSes), `ports` (`homunculi.py` on three OSes, Go from `setup-go` v7.1.0 pinned by SHA) and `browser` (`checks/fish-browser.mjs` in Chromium, Firefox and WebKit). Not checked here: the jobs' own runs; the branch's CI run settles them.
- [W] README, The Law of U: *Its own number*, Justichuu's three lines of 8 Dec 2026 (the first two found by AATM, filed 22:56 and 22:58 UTC) with Claude's reading marked [A]. Documentation only; no code changed.
- [W] Added `verify_bilingual_nlp()` (`BILINGUAL_CASES`: 18 cross-linguistic items across 8 languages covering all 9 `U^2` states vs `K3` and Classical) in `u2_lemme.py` and `test_bilingual_nlp_benchmark` in `test_u2_lemme.py`.

### Fixed

- [W] 2026-12-17: `why.js` answered `["constructor", f, g]` with f (a prototype lookup) and took a string or array as witnesses; `why.py` raised. Wrong part counts were answered with parts dropped. Both now refuse with one message, `GRAMMAR`, and hear witnesses in JavaScript's key order.
- [W] 2026-12-17: `why.py` printed in the console's code page and raised on a lone surrogate; it now writes UTF-8 and escapes a lone surrogate as `JSON.stringify` does.
- [W] 2026-12-17: `u.py`'s `u()` refused `\x85` and `\x1c`-`\x1f` and accepted `\ufeff`, the opposite of `u.js`; it now strips exactly what JavaScript's `trim()` strips.
- [W] 2026-12-17: `u.mjs`: a stale unregister handle deleted a later adapter of the same name; a burn longer than any date could hold threw after hiding the display. Both fixed, with tests; `run.html` rebuilt.
- [W] 2026-12-17: `u5.js` `fromU5` read an array with holes as a number (13 for `[, , "1", "1", "1"]`); it now refuses it.
- [W] 2026-12-17: `u2_lemme.py` crashed without `../star/star.py`; T1d is now an unmeasured row (U) and `main()` exits 2. `mutate_u2_lemme.py` counts only failed rows as catching a fault.
- [W] 2026-12-17: `homunculi.py` exited 0 with ports unmeasured; it now exits 2, survives a runtime that cannot start or never finishes, and runs its compiled ports and `gcc` on Windows.
- [W] 2026-12-17: `homunculi.py` ran a bare `bash`, and on the Windows CI runner that started the WSL launcher, which exits 1; it now runs the program `which` found. The runtime column prints the program's name, not its full path.
- [W] 2026-12-17: `homunculi.py --skip=` with nothing after it printed an empty "skipped" line; an empty skip now skips nothing and says nothing.
- [W] 2026-12-28: `u.sed` and `u.bc` printed `match 1` without measuring it, so a broken table still said it matched. `u.sql` measured its match but printed the guard's `1` without asking the CHECK. Each now measures it, and `test/ports-measure.test.mjs` breaks a rule in each to see the 0.
- [W] 2026-12-28: `u2_lemme.py`, its tests and its planted faults stopped with an import error for anyone without `star.py`, which is not in this repository. That one check now reads U, the rest run, and the program exits 2 as `verify.mjs` does for a check not read.
- [W] 2026-12-28: `node u.js` printed nothing when the folder was reached through a link.
- [W] 2026-12-28: `why.py` crashed when its output was not UTF-8 (`PYTHONIOENCODING=cp1252` here) and a reason held characters outside it, or half a character, and listed whole-number witness names in another order than `why.js`.
- [W] 2026-12-28: Calling an old unregister from `u.mjs` twice removed the adapter registered after it.
- [R] 2026-12-28: `u.ps1` took `U` as `u`, in a face and in its tape. It now refuses it. Not checked: PowerShell was not here to run it.
- [W] 2026-12-16: Refreshed the `SHA256SUMS.txt` entries for `README.md`, `verify.mjs`, `why.py`, `package.json` and the three pages, which changed on 14 and 15 Dec without the manifest, so `npm run check` stopped at its first step ("Source differs: README.md"). Version 1.4.1, stamped in the footers of `browser.html`, `run.html` and `uui.html`.
- [W] Refreshed all 47 LF-byte SHA-256 entries in `SHA256SUMS.txt` (fixing 4 consecutive GitHub Actions runs failing at `checks/verify-sources.mjs` since `d1f7200`).
- [W] Updated `test/version.test.mjs` to resolve `U_PYTHON`/`python3`/`python`, invoke Node via `process.execPath`, escape `\.` in the footer regex, clean up temp directories in `try/finally`, and assert symlinked invocation.
- [W] Updated `version.mjs` direct-invocation guard (`sameFile`) to compare `realpathSync.native` paths so symlinks and platform temp aliases (e.g., macOS `/var` -> `/private/var`) do not suppress output, and annotated empty `catch` blocks (`eslint` clean).
- [R] 2026-12-14: README *Checks* now says `verify.mjs` compares the tapes of `u.js`, `u.py` and `u.sh`, not every port, and that `build-browser.mjs --check` checks `run.html`. The header comment in `verify.mjs` says the same.
- [R] 2026-12-14: The `why.py` help text points to `node why-cli.mjs`, not `node why.js`, which reads no input.
- [R] 2026-12-14: Corrected two older entries: the depth 2 count under 1.4.0 is 8645, as `test/why.test.mjs` asserts, and the 1.2.0 audio line says the silent clip is not in this repository.

### Changed

- [W] 2026-12-17: CI actions `checkout` v4.4.0 to v7.0.1 and `setup-node` v4.4.0 to v7.2.0, still pinned by SHA, after reading each major's breaking changes; none applies to this workflow.
- [W] Consolidated `u2_lemme.py` subalgebra embedding loops into `_check_embedding` and cached pair/triple operations (`twice.py` `0` leads).
- [W] Added `"check"` script in `package.json` mirroring `.github/workflows/check.yml` (`verify-sources.mjs`, `build-browser.mjs --check`, `npm test`, `example.mjs`) and documented `npm run check` and `SHA256SUMS.txt` maintenance in `AGENTS.md`.

## [1.4.0] - 2026-10-17

### Added

- [W] Reasons that travel (`why.js`, export `./why`): a u keeps the sentence that would settle it through `not`,
  `and` and `or`. Two u's keep both reasons, in order, once each; a settled answer keeps none. No reason that some
  combination of answers could need is ever dropped (every formula to depth 2, 8645 of them, and 3000 sampled at
  depth 4, checked against every answer); one step keeps exactly the u's that could change it. Faces are u's own.
  Not checked: the shell port carries no reasons.
- [W] Is it settled? (`settled` in `why.js`): asked of the knowing, not the value: 1 when a value is 1 or 0, 0 when
  it is u, never u. u's not, and and or build 197 of the 19683 rules over two inputs; with `settled` they build all
  19683 (both counted by the tests). It keeps what would change it, so a 1 or 0 with reasons is known now, not final.
- [W] Witnesses (`witnesses` in `why.js`): several named witnesses working as one answer, any of them free to be u.
  1 only when every one says 1, 0 only when every one says 0, u otherwise: the U2-byte's rule, never a vote. A
  disagreement is a reason naming who said what. `settle(formula, settlers)` asks every settler each question;
  a settler that throws or answers with a bare u is heard as u. U holds no settler of its own.
- [W] Who answered (`by` on every value in `why.js`): `settle` names each answer as "witness: question"; a face rests
  on the answers its `by` names and the questions its reasons name, and on nothing else (checked against every
  table of answers). `why.py`, the Python port, gives the same answers as `why.js`, byte for byte, over 4068
  formulas, in `verify.mjs`. Not checked: the shell port carries no reasons.
- [W] u-bytes (`u-byte.js`, export `./u-byte`): a run of 1, 0 and u that closes on a third u, with a depth you set.
  Each u-byte is two parts, the bits between the u's and where the u's are set, and rebuilds from them exactly.
  Two ways to close, both kept: `whole` (the third u anywhere) and `every` (three u side by side, so each bit
  carries none, one or two u in front of it). Counted over every stream on 9 October 2026: 5 bits make 672
  u-bytes by `whole` (32 bit values times 21 placements), 4 bits make 1296 by `every` (16 times 81);
  `test/u-byte.test.mjs` keeps those counts. Built on u.js; no table of its own.
- [W] U6 (`u6.js`, export `./u6`): two 3-value logics, the halves `chuu` and `chau`, each with u's faces, make six
  values; the mirror swaps the half and keeps the face; not, and and or are u's own inside one half. Built on u.js.
- [W] U in Python (`u.py`, class `U`): `U(True)` is 1, `U(False)` is 0, `U(None, why)` is u and still names what would
  settle it; `& | ~` are u's own and, or and not; `bool()` of u refuses, as SQL's unknown is never true or false.

### Changed

- [W] `u.js` loads Node's `node:url` only when run as a program, and `why.js` imports only `u.js`, so both import
  in a browser (seen in Chromium); `why.js`'s stdin command line is `why-cli.mjs`.
- [W] Public text names Justichuu instead of using pronouns (`u.js`, `u.py`, `u2.js`, `run.html`). Comments only;
  the tape is unchanged.

### Fixed

- [W] A u-bit is one of u's faces: U2's `pack` and U5's reader refused nothing that merely looked like one, so an
  inherited name such as `toString` packed as u and `["1"]` packed as a true witness. Both now ask u's own faces.

## [1.3.3] - 2026-10-08

### Fixed

- [W] Run U's fish note now describes its window as "from 0 to one and three
  tenths". The code keeps its numeric values. All 46 Node tests, three runtime
  tapes and Chromium, Firefox and WebKit interaction checks pass, including
  the offline download. The browser entries match their source.
- [W] Python gzip at level 9 measures 15,928 bytes, up from 15,919 in 1.3.2.
  The existing 14,600-byte site budget
  remains exceeded. This is a local compression measurement, not a measured
  hosted transfer. Physical-phone and assistive-technology use remain unchecked.

## [1.3.2] - 2026-10-08

### Fixed

- [W] The child-scale readout now says 55%, using the existing number
  formatter instead of exposing floating-point residue. The browser
  regression failed before the fix and checks depths 0, 3 and 6 plus the
  actual offline download. Geometry and logic are unchanged.

## [1.3.1] - 2026-10-08

### Fixed

- [W] The fractal depth slider now has an explicit association with its
  visible label. Previously the nested output received that implicit label
  and the slider had no accessible name. The new browser regression failed
  before the fix. Keyboard depth behavior and the drawing are unchanged.
- Physical assistive technology remains unobserved; the regression checks
  the browser's accessible role/name and native label association.

## [1.3.0] - 2026-10-08

### Added

- [W] Run U's fractal depth control builds a branching tree of 1–127 cycloid
  fish while retaining angle, phase, pace and the original carried state.
  `u/fish-fractal` exports the reusable similarities. Four new tests pass
  (46 total); keyboard depth changes and offline use pass in three browsers.
  The screen identifies the construction as a finite preview.
- [W] `u/fish` carries 0, 1 or a reasoned u through progress, preserves branch
  identity at crossings, and delegates negation to U. The seven cases in
  `test/fish.test.mjs` pass, including a regression for ineffective positive
  advances at large floating-point progress.
- [W] Run U has manual swimming, NOT, crossing inspection and restart, with
  genuine cycloid segments, adjustable angle/phase/pace, dotted tails and two
  labelled unsettled candidates. `checks/fish-browser.mjs`
  passed in Chromium, Firefox and WebKit at 320/980px and through the actual
  offline download. No page errors or HTTP requests were observed.
- [A] The fish is a proposed representation of state transport and negation.
  Defaults are illustrative. [FISH.md](FISH.md) records the account written
  first, the owner's cycloid/asymmetry correction and fresh observations.
- [W] The symmetric reference is a reflection at equal progress. The default
  asymmetric branches meet at different process times; the bounded numerical
  crossing search reports failure if it cannot locate a second intersection.
  Exported `graphFor` expressions produced 640 enclosed cells in iDoMath's
  actual calculator, with no unsettled cells.

### Changed

- [W] The browser builder includes the shared fish source and accepts `--site`
  for an explicit existing-site export or comparison. Existing logic tables,
  their 22-result tape and U2/U5 encodings are unchanged.

### Not checked

- Physical phones, assistive technology use and live deployment. This model
  does not supply geometric AND/OR or establish that logic requires a fish.

## [1.2.1] - 2026-10-06

### Fixed

- [W] The 1.2.0 release manifest hashed `PROVENANCE.md` and `test/logic.test.mjs` with
  Windows line endings, so `checks/verify-sources.mjs` failed on GitHub. Every hash is now
  taken from the committed bytes. No code changed.

## [1.2.0] - 2026-10-06

### Added

- [W] U2-bytes (`u2.js`): three witnesses in four bits, two bits and one u-bit, every
  face built from `u.js`; `test/u2.test.mjs`.
- [W] U5-bytes (`u5.js`): five u-bits hold 3^5 = 243 values in one eight-bit byte; the
  13 byte values above 242 unpack to u; `test/u5.test.mjs`.
- [W] `test/number.test.mjs`: u is one half (not, and, or are 1 - x, min and max).
- [R] `audio.mjs` asks iOS for the playback session before any sound, so the ringer
  switch should no longer mute it; a silent loop keeps older iOS awake if the host serves
  `/assets/silence.wav`, which is not in this repository. Not run on a
  physical iPhone here; `test/audio.test.mjs` passes in Node, which has no window.
- [W] Package exports `./u2` and `./u5`.
- [W] Retained the device repository's contributor instructions in `AGENTS.md`.

### Changed

- [W] Joined the original core and device histories to `nostalgia` without
  replacing the newer U source. Namespaced history tags retain all original refs
  and release tags; the perennial experiment keeps its own retained branch.
- [W] Reassociated the existing device worktree with U, preserving its working
  files, index and reflog. The other linked worktree stays unchanged.
- [W] `checks/verify-sources.mjs` says what it establishes and what it does not: the
  manifest is generated from the same files, so it proves bytes unchanged, not correctness.
- [W] The release manifest lists `u2.js`, `u5.js` and their tests, and matches README and audio again.

### Removed

- [W] Removed the retired top-level `u-core` and `u-device` checkouts after
  verifying every original Git object in U. The only untracked content removed
  was the generated core burn temporary file; no private state was found.

### Fixed

- [W] Pinned U's prior reflog commits and otherwise unreachable objects with
  Git refs, retaining that local recovery evidence.

### Validation

- [W] Node v26.7.0 on Windows, 6 Oct 2026: `node verify.mjs` agreed across 3 of 3
  runtimes; `node --test` over the six test files, 35 of 35 passed;
  `sha256sum -c SHA256SUMS.txt` matched every listed file.
- [W] All 245 original Git objects are present (2 Oct consolidation). Windows Git sees
  both retained worktrees; application source is unchanged by the consolidation.

### Not checked

- Physical devices, including the iOS sound change on a real iPhone. Settled by
  playing a page that uses `audio.mjs` on an iPhone with the ringer switch off.
