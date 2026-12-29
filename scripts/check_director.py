#!/usr/bin/env python3
"""Fails when LobbyDirector looks its game modes up behind `??` on a field that already has a value: the lookup then
never runs and no round can start. Fixed in b80018d, lost in fb51634. Fails too when a synced value is not sent to
clients in RpcMirror, when the HUD draws its menu from MenuOpen (the host's menu would cover every client's screen), or when
bots are not tagged. Usage: python3 scripts/check_director.py [--selftest]"""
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


def not_sent(src):
    synced = re.findall(r"\[Sync\([^\]]*\)\]\s*public\s+\w+\s+(\w+)", re.sub(r"//[^\n]*", "", src))   # [Property, Sync] is set in the scene
    body = re.search(r"void RpcMirror\([^)]*\)\s*\{(.*?)\n\t\}", src, re.S)
    missing = [n for n in synced if not body or not re.search(rf"\b{n} = ", body.group(1))]
    return f"not sent to clients: {', '.join(missing)}" if missing or not synced else ""


def hud_wrong(src):
    return "LobbyHud reads MenuOpen, the host's menu; use MenuVisible" if re.search(r"\bDir\??\.MenuOpen\b", src) else ""


def bots_wrong(src):
    m, spawn = re.search(r"Tags\.Add\(\s*\"bot\"", src), src.find(".NetworkSpawn(")
    return "" if m and m.start() < spawn else "LobbyNetworkManager does not tag bots before it spawns them"


if __name__ == "__main__":
    if "--selftest" in sys.argv:
        field = "IReadOnlyList<IGameMode> _modes = Array.Empty<IGameMode>();\n"
        assert broken(field + "IReadOnlyList<IGameMode> Modes => _modes ?? ResolveModes();")
        assert broken(field + "IReadOnlyList<IGameMode> Modes => _modes;")
        assert not broken(field + "bool _r;\nIReadOnlyList<IGameMode> Modes => _r ? _modes : ResolveModes();")
        sync = "[Sync( SyncFlags.FromHost )] public int A { get; set; }\n"
        assert not_sent(sync) and not_sent(sync + "void RpcMirror( int a )\n\t{\n\t\tB = a;\n\t}")
        assert not not_sent(sync + "void RpcMirror( int a )\n\t{\n\t\tA = a;\n\t}")
        assert hud_wrong("else if ( Dir.MenuOpen || Dir.SuggestMenuOpen )") and not hud_wrong("else if ( Dir.MenuVisible )")
        assert bots_wrong("go.NetworkSpawn();") and bots_wrong('go.NetworkSpawn(); go.Tags.Add( "bot" );')
        assert not bots_wrong('go.Tags.Add( "bot" ); go.NetworkSpawn();')
        print("selftest ok")
    src = FILE.read_text(encoding="utf-8-sig")
    why = (broken(src) or not_sent(src)
           or hud_wrong((FILE.parent / "Examples/UI/LobbyHud.razor").read_text(encoding="utf-8-sig"))
           or bots_wrong((FILE.parent / "LobbyNetworkManager.cs").read_text(encoding="utf-8-sig")))
    print(f"LobbyDirector: {why}" if why else "LobbyDirector: modes are looked up, every synced value is sent")
    sys.exit(1 if why else 0)
