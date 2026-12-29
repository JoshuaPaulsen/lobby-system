#!/usr/bin/env python3
"""Fails when LobbyDirector looks its game modes up behind `??` on a field that already has a value: the lookup then
never runs and no round can start. Fixed in b80018d, lost in fb51634. Usage: python3 scripts/check_modes.py [--selftest]"""
import pathlib, re, sys

FILE = pathlib.Path(__file__).resolve().parent.parent / "Libraries/LobbySystem/Code/LobbyDirector.cs"


def broken(src):
    code = re.sub(r"//[^\n]*", "", src)
    getter = re.search(r"\bModes\s*=>\s*([^;]+);", code)
    if not getter or "ResolveModes()" not in getter.group(1):
        return "Modes does not call ResolveModes()"
    if "??" in getter.group(1) and re.search(r"\b_modes\s*=\s*(?!null)[^=;][^;]*;", code[:getter.start()]):
        return "_modes starts with a value, so ResolveModes() after ?? never runs"
    return ""


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        field = "IReadOnlyList<IGameMode> _modes = Array.Empty<IGameMode>();\n"
        assert broken(field + "IReadOnlyList<IGameMode> Modes => _modes ?? ResolveModes();")
        assert broken(field + "IReadOnlyList<IGameMode> Modes => _modes;")
        assert not broken(field + "bool _r;\nIReadOnlyList<IGameMode> Modes => _r ? _modes : ResolveModes();")
        print("selftest ok")
    why = broken(FILE.read_text(encoding="utf-8-sig"))
    print(f"LobbyDirector: {why}" if why else "LobbyDirector: modes are looked up")
    sys.exit(1 if why else 0)
