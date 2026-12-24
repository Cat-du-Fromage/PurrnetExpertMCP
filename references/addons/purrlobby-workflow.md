# PurrLobby: menu -> lobby -> session -> game -> return

Official: `tools/purrlobby/{README.md,getting-started.md,scene-setup.md,providers.md,how-it-works.md,in-game.md,nakama.md,custom-providers.md,customizing-the-ui.md}`, plus PurrBackend lobby/host docs `services/backend/{lobbies.md,game-hosts.md,matchmaking.md}`.

## Quick starting point (verify installed version)
1. **Install & `PurrUI` version gate**: `PurrLobby` (`dev.purrnet.purrlobby`) **`v1.x`** required `PurrUI` (`dev.purrnet.ui`); **`v2.0.0-beta.1+` removed the `PurrUI` dependency** and ships bundled `UIKit` under `PurrNet.Lobby.UI` (migrate existing custom screens via **Tools -> PurrNet -> PurrLobby -> Move Screens Off PurrUI...**).
2. **Never edit in place under `Assets/PurrLobby`**: Updating the package overwrites files inside `Assets/PurrLobby` — duplicate scenes, prefabs, and orchestrators outside that folder before customizing. Open shipped `MenuScene.unity`, include both menu and game scenes in **Build Settings**, and test with two peers (pass `-purrlobby-account <name>` for multi-account local testing).
3. **Orchestrator presets**: Assign `LobbyManager`'s `GameOrchestrator` asset (`Orchestrator.PurrNet`, `Orchestrator.Steam`, `Orchestrator.Nakama`, `Orchestrator.PurrNetSteam`, `ServiceCasual`, `ServiceRanked` — generate service matchmaking assets via **Tools -> PurrNet -> PurrLobby -> Create Service Matchmaking Presets**); configure provider slots and **Game Allocator -> Game Scene**.
4. **Game scene, auto-start & `GameSession`**: The game scene needs a `NetworkManager`; PurrLobby temporarily suppresses auto-start via `NetworkManager.DisableFlags()` during scene load (do not disable flags globally without checking your version). The allocator configures the transport and creates `GameSession` (supports `GameSession.hostMigration`, default **Reconnect Timeout 15s**, return to menu, and optional `SessionManager` pause/game-over UI). Built-in voice integration compiles automatically when `PURR_VOICE` is defined.
5. **Providers & allocators**:
   - Capabilities (`CreateLobby`, `JoinLobbyById`/`Code`, `JoinRandom`, `QueryLobbies`, `PrivateLobbies`) vary by provider; UI exposes only supported ones.
   - **PurrNet backend** (`dev.purrnet.services` + free production `PurrTransport` relay): uses `PurrServices.auth`, `.lobbies`, `StartGameAsync`, `onGameChanged`, and **Game Hosts** (free PurrRelay default; *"My own servers"* Edgegap/Gameye Early Access).
   - **Dedicated servers (`DedicatedGameServer`)**: Auto-activates when `PURR_SERVER_KEY` is set; Gameye/Edgegap auto-discovery works with `PURR_LISTEN_PORT` alone; report match results with `ReportResultAsync`.
   - **Steam**: PurrLobby Steam lobbies use Steamworks (`Steamworks.NET`), while `SteamTransport` supports either `Steamworks.NET` or `Facepunch.Steamworks` (`dev.purrnet.facepunch`); verify provider requirements before swapping.
   - **Nakama**: Requires Nakama UPM (`com.heroiclabs.nakama-unity`), **`.NET Standard 2.1`**, and **Android System TLS** on Android. **`NakamaGameAllocator` uses Nakama's WebSocket relay (turn-based only)** — swap to `PurrTransportGameAllocator` or `SteamGameAllocator` for fast-paced games.
6. **WebGL**: Avoid `Task.Delay` in lobby/UI async flows on WebGL — use `DelayAsync` instead.

Tests: 1/2/4 players (`-purrlobby-account`); private lobby/join code; ready state; invite; game scene startup without double auto-start; `GameSession.hostMigration`; disconnect/reconnect (15s timeout); dedicated `PURR_SERVER_KEY` flow; WebGL if targeted.
