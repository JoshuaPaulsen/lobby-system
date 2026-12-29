# Changelog

## Unreleased
- Fixed: no round could start, because the game modes were never looked up.
- Fixed: clients, and players who joined late, saw 00:00, no banner and no results when the director was an ordinary scene object, as in the demo.
- Bots carry the tag `bot`.
- New `MenuVisible`: use it in your HUD instead of `MenuOpen`, which is the host's menu and is now true on clients too.

## 0.2.0
- Reworked into a clean multiplayer template you press Play on, with no game-specific theming.
- Player: the standard s&box Citizen with a working third-person controller (`LobbyPlayer`: WASD, run, jump, camera, animation) that implements `ILobbyAgent`.
- Bots fall to the ground and wander instead of freezing in mid-air.
- Example gamemode: `ExampleMode` and `ExampleModeCatalog`, a bare reference mode that just runs the round timer.
- HUD: `LobbyHud` for lobby state, the mode menu, and the timer.
- Framework: `LobbyDirector`, `LobbyNetworkManager`, `LobbyModeButton`, `IGameMode`, `IGameModeCatalog`, `ILobbyAgent`, `LobbyState`.

## 0.1.0
- Reusable lobby and round framework: round lifecycle, auto-host with Steam join, per-connection pawn spawning, mode menu, synced timer, map load, and agent tracking.
