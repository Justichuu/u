#!/usr/bin/env python3
# SPDX-License-Identifier: LicenseRef-U-Device-1.0 OR MIT
# Homunculi of U across Universal Languages: modal clones (all 1 on the 22-char tape)
# vs. physical homunculi (1 != 2 in genome bytes, habitat survival, and startup ms).

from __future__ import annotations
from pathlib import Path
import shutil
import statistics
import subprocess
import sys
import tempfile
import time

ROOT = Path(__file__).resolve().parent
KNOWN = "01u10u000u0u11110u1uu1"

PORTS = [
    ("JavaScript", "u.js", "node", ["node", "u.js"]),
    ("Python", "u.py", "python3", ["python3", "u.py"]),
    ("POSIX sh", "u.sh", "sh", ["sh", "u.sh"]),
    ("Bash", "u.sh", "bash", ["bash", "u.sh"]),
    ("Perl", "u.pl", "perl", ["perl", "u.pl"]),
    ("GNU AWK", "u.awk", "gawk", ["gawk", "-f", "u.awk"]),
    ("mawk", "u.awk", "mawk", ["mawk", "-f", "u.awk"]),
    ("POSIX sed", "u.sed", "sed", ["sed", "-nf", "u.sed", "u.sed"]),
    ("POSIX bc", "u.bc", "bc", ["bc", "-q", "u.bc"]),
    ("SQL (SQLite)", "u.sql", "sqlite3", ["sqlite3"]),
    ("ISO C99", "u.c", "cc", ["cc", "-O2", "u.c"]),
    ("Rust", "u.rs", "rustc", ["rustc", "-O", "u.rs"]),
    ("Go", "u.go", "go", ["go", "run", "u.go"]),
    ("Ruby", "u.rb", "ruby", ["ruby", "u.rb"]),
    ("PowerShell", "u.ps1", "pwsh", ["pwsh", "-NoProfile", "-File", "u.ps1"]),
]


def parse_tape(stdout: str) -> tuple[str, bool]:
    tape_val = ""
    match_val = False
    for line in stdout.splitlines():
        parts = line.strip().split()
        if len(parts) >= 2 and parts[0] == "tape":
            tape_val = parts[1]
        elif len(parts) >= 2 and parts[0] == "match":
            match_val = parts[1] in ("1", "True", "true")
    return tape_val, match_val and (tape_val == KNOWN)


def measure_port(lang: str, src: str, binary: str, cmd: list[str], runs: int = 3) -> dict:
    src_path = ROOT / src
    size_bytes = src_path.stat().st_size if src_path.exists() else 0
    exe = shutil.which(binary)
    if not exe:
        return {
            "lang": lang,
            "src": src,
            "binary": binary,
            "bytes": size_bytes,
            "face": "u",
            "tape": "",
            "ms": None,
            "why": f"install `{binary}` on PATH and run `{src}` to settle this port",
        }

    times_ms: list[float] = []
    stdout_last = ""
    with tempfile.TemporaryDirectory() as tmp:
        run_cmd = list(cmd)
        stdin_bytes = None
        if binary in ("cc", "rustc"):
            out_bin = Path(tmp) / "u_bin"
            comp = subprocess.run(
                [*cmd, "-o", str(out_bin)],
                cwd=ROOT,
                capture_output=True,
                text=True,
            )
            if comp.returncode != 0:
                return {
                    "lang": lang,
                    "src": src,
                    "binary": binary,
                    "bytes": size_bytes,
                    # Not built is not run: the port is unwitnessed (u), not wrong (0). 2 Nov 2026: WSL's `cc` was
                    # the LLD linker, and its "unknown directive: static" said nothing about u.c.
                    "face": "u",
                    "tape": "",
                    "ms": None,
                    "why": "not built here: " + ((comp.stderr.strip().splitlines() or ["compile failed"])[0])
                           + f"; settle with a working `{binary}`",
                }
            run_cmd = [str(out_bin)]
        elif binary == "sqlite3":
            stdin_bytes = src_path.read_bytes()

        for _ in range(runs):
            t0 = time.perf_counter()
            proc = subprocess.run(
                run_cmd,
                cwd=ROOT,
                input=stdin_bytes,
                capture_output=True,
            )
            t1 = time.perf_counter()
            times_ms.append((t1 - t0) * 1000.0)
            stdout_last = proc.stdout.decode("utf-8", errors="replace")
            if proc.returncode != 0:
                return {
                    "lang": lang,
                    "src": src,
                    "binary": binary,
                    "bytes": size_bytes,
                    "face": "0",
                    "tape": "",
                    "ms": round(statistics.median(times_ms), 2),
                    "why": proc.stderr.decode("utf-8", errors="replace").strip() or f"exit {proc.returncode}",
                }

    tape_val, ok = parse_tape(stdout_last)
    return {
        "lang": lang,
        "src": src,
        "binary": binary,
        "bytes": size_bytes,
        "face": "1" if ok else "0",
        "tape": tape_val,
        "ms": round(statistics.median(times_ms), 2),
        "why": "" if ok else f"expected {KNOWN}, got {tape_val!r}",
    }


def main() -> int:
    rows = [measure_port(*p) for p in PORTS]
    alive = [r for r in rows if r["face"] == "1"]
    failed = [r for r in rows if r["face"] == "0"]
    unsettled = [r for r in rows if r["face"] == "u"]

    print(f"{'language':<14} {'file':<8} {'runtime':<9} {'face':<4} {'bytes':>6} {'median_ms':>9}  tape / why")
    print("-" * 86)
    for r in rows:
        ms_str = f"{r['ms']:.2f}" if r["ms"] is not None else "u"
        note = r["tape"] if r["face"] == "1" else r["why"]
        print(f"{r['lang']:<14} {r['src']:<8} {r['binary']:<9} {r['face']:<4} {r['bytes']:>6} {ms_str:>9}  {note}")

    print("-" * 86)
    print(f"modal_tape     {KNOWN}")
    print(f"witnessed_1    {len(alive)}/{len(rows)}")
    print(f"failed_0       {len(failed)}/{len(rows)}")
    print(f"unsettled_u    {len(unsettled)}/{len(rows)}")
    return 1 if failed else (2 if unsettled and not alive else 0)


if __name__ == "__main__":
    if "--version" in sys.argv:
        from version import line
        print(line("homunculi"))
        raise SystemExit
    sys.exit(main())
