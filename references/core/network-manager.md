# NetworkManager, startup, bots, and host migration

**Official sources**: `systems-and-modules/network-manager/README.md`, `connection-and-player-events.md`, `network-rules.md`, `systems-and-modules/bots.md`, `systems-and-modules/host-migration/README.md`, `systems-and-modules/transports/README.md`.

## Contract & defaults
- **`NetworkManager` defaults**: `_tickRate = 20`, `_cookieScope = CookieScope.LiveWithProcess`, `_mtuExceededBehaviour = MTUExceededBehaviour.Fragment`, `_startServerFlags` / `_startClientFlags` (`StartFlags`: `None`, `Editor`, `Clone`, `ClientBuild`, `ServerBuild`). For bare-metal transport/module setups without the full `NetworkManager` MonoBehaviour, PurrNet also ships **`RawNetManager`**.
- **`Awake()` caveat**: `networkManager` is **`null`** inside `NetworkBehaviour.Awake()`. Subscribe to manager events in parameterless `OnSpawned()` (or after `NetworkManager.main` initializes) — or use `NetworkManager.onAnyClientConnectionState` / `onAnyServerConnectionState` for static global listeners.
- Disable auto-start flags **before** initialization when connecting after matchmaking/lobby. `StartClient` transitions `Disconnected` → `Connecting` asynchronously; never spawn duplicate connect loops.
- Separate transport state (socket), authentication, `PlayerID`, loaded scene, and observation — none implies the others.

## Bots (`systems-and-modules/bots.md`)
- Spawn server-side AI bots exclusively via **`networkManager.playerModule.CreateBot()`** (never hand-construct `new PlayerID(..., true)`).
- Bots trigger `onPlayerJoined` with **`player.isBot == true`** — always filter `if (player.isBot)` in human-only flows (UI, lobbies, host migration). Remove bots or players via `networkManager.KickPlayer(PlayerID)`.

## Key runtime APIs (`v1.26.0`–`v1.28.0-beta`)
- **`NetworkManager.ReceiveNow()`** (`v1.27.0`): drains arrived transport packets immediately without waiting for `Update` (do not invoke re-entrantly inside a receive handler).
- **Tick & lifecycle events**: `onPreTick`, `onTick`, `onPostTick`, `onLocalPlayerReceivedID`, `onAuthenticationDenied`, `onClientSpawnValidate`, `onClientDisconnected(ClientDisconnectInfo)`, `onClientStopRequested`, `onAnyClientConnectionState`, `onAnyServerConnectionState`.
- **Host migration (`v1.27.0+` & `dev.purrnet.host-migration`)**: `isPromotedHost`, `isTranferingToNewServer` (exact PurrNet property spelling), `CancelHostMigration`, `PreserveClientStateForHostMigration`, `keepClientStateOnFailedHostMigration`, `hostMigrationRejoinTimeout` (`30f`), `isHostMigrationRosterPending`, `ConfirmHostMigrationPlayerDeparture`, `onHostMigrationPlayerReturned`/`Departed`/`RosterSettled`. See `host-migration.md`.
- **Consensus preview (`v1.27.0` / `v1.28.0-beta`)**: under `PurrTransport` **Hosting Mode → Consensus** (Cheetah), `StartHost()` starts immediately with the creator playing as a client (room capacity expanded 8 → 32 → **64 players** in `v1.28.0-beta.1..2`). `PlayerSpawner` waits for host promotion before spawning scene players (`v1.28.0-beta.5`).

## Check
Host, 2 remote clients, headless dedicated server, bots (`isBot`), reconnection, host migration, and multi-build startup; no duplicate managers or unintended `127.0.0.1` auto-connects.
