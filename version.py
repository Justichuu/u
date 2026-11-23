"""The version of this repo, in one place (Stone I): every app here asks this file.

Order, stop at the first that answers: 1. declared in DECLARED below, shown v<number>;
2. made from git (git describe when there are tags, else r<commit count>+<sha7>, -dirty if uncommitted);
3. U, shown vU with its reason. A number is never made up.
python version.py prints it; python version.py --stamp page.html writes it into the page's version marker.
"""
import re
import subprocess
import sys
from pathlib import Path

ROOT = (Path(__file__).resolve().parent / ".").resolve()
DECLARED = [("package.json", r'"version"\s*:\s*"([^"]+)"')]  # (file, pattern): the first file whose pattern matches is the source


def _git(*a):
    return subprocess.run(["git", "-C", str(ROOT), *a], capture_output=True, text=True, timeout=15, check=True).stdout.strip()


def version():
    """{face, text, source, reason}: face "1" with v1.2.3 or r57+abc1234, or face "U" with vU and why."""
    for name, pat in DECLARED:
        try:
            m = re.search(pat, (ROOT / name).read_text(encoding="utf-8"), re.M)
            if m:
                return {"face": "1", "text": "v" + m.group(1), "source": name, "reason": ""}
        except OSError:
            pass
    try:
        dirty = "-dirty" if _git("status", "--porcelain") else ""
        try:
            text = _git("describe", "--tags", "--dirty")
        except subprocess.CalledProcessError:
            text = f"r{_git('rev-list', '--count', 'HEAD')}+{_git('rev-parse', '--short=7', 'HEAD')}{dirty}"
        return {"face": "1", "text": text, "source": "git", "reason": ""}
    except (OSError, subprocess.SubprocessError) as e:
        return {"face": "U", "text": "vU", "source": "", "reason": f"no version declared and git unreadable ({type(e).__name__}); declare a version, or run from a git checkout"}


def line(name=""):
    """One line for --version and help: 'name v1.4.0 (package.json)' or 'name vU (reason)'."""
    v = version()
    return f"{name + ' ' if name else ''}{v['text']} ({v['source'] or v['reason']})"


def stamp(path):
    """Write the version into the page between <!--version--> and <!--/version-->, greyed when U."""
    v = version()
    tip = (v["source"] or v["reason"]).replace('"', "'")
    grey = ' style="color:var(--muted,#888)"' if v["face"] == "U" else ""
    span = f'<!--version--><span class="ver" title="{tip}"{grey}>{v["text"]}</span><!--/version-->'
    p = Path(path)
    s = p.read_bytes().decode("utf-8")
    out = re.sub(r"<!--version-->.*?<!--/version-->", lambda _: span, s, flags=re.S)
    if out != s:
        p.write_bytes(out.encode("utf-8"))
    return span


if __name__ == "__main__":
    if len(sys.argv) > 2 and sys.argv[1] == "--stamp":
        print(stamp(sys.argv[2]))
    else:
        print(line())
