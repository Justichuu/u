"""homunculi.py's exit door: 0 all measured and agreeing, 1 a failure, 2 nothing failed and a port not measured."""
import importlib.util
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
spec = importlib.util.spec_from_file_location("homunculi", ROOT / "homunculi.py")
homunculi = importlib.util.module_from_spec(spec)
spec.loader.exec_module(homunculi)
PY = ("Python", "u.py", sys.executable, [sys.executable, "u.py"])


def run(monkeypatch, ports, *args):
    monkeypatch.setattr(homunculi, "PORTS", ports)
    monkeypatch.setattr(sys, "argv", ["homunculi.py", *args])
    return homunculi.main()


def test_all_measured_is_0(monkeypatch):
    assert run(monkeypatch, [PY]) == 0


def test_a_missing_runtime_is_2_even_beside_a_witnessed_one(monkeypatch):
    assert run(monkeypatch, [PY, ("Nothing", "u.py", "no-such-runtime-u", ["no-such-runtime-u"])]) == 2


def test_a_wrong_tape_is_1(monkeypatch):
    assert run(monkeypatch, [PY, ("Echo", "u.py", sys.executable, [sys.executable, "-c", "print('tape 0')"])]) == 1


def test_a_skip_is_named_and_not_counted(monkeypatch, capsys):
    assert run(monkeypatch, [PY, ("Nothing", "u.py", "no-such-runtime-u", ["x"])], "--skip=no-such-runtime-u") == 0
    assert "no-such-runtime-u (by request, not measured)" in capsys.readouterr().out


def test_a_runtime_that_cannot_start_is_u_not_a_crash(monkeypatch):
    def boom(*a, **k):
        raise PermissionError(13, "Permission denied")
    monkeypatch.setattr(homunculi, "measure_port", boom)
    assert homunculi.measure(*PY)["face"] == "u"
