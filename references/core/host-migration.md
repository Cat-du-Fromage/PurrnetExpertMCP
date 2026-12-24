# Host Migration — end-to-end guide

**Official sources**: `systems-and-modules/host-migration/{README.md,getting-started.md,graceful-handoff.md,transport-adapters.md,events-and-state.md}`.

## 1. Package & prerequisites
- Install **`dev.purrnet.host-migration`** (`v1.0.1` stable, `v1.1.0-preview.1` preview; MIT, free) via **Tools → PurrNet → PurrNet Packages** or `https://github.com/PurrNet/HostMigration.git?path=/Assets/Tool#v1.0.1`.
- Requires **PurrNet `>= 1.27.0`** (do **not** enable **Client Only Builds** / `PURRNET_CLIENT_ONLY_BUILDS`, which strips server promotion). **Omit `HostMigrationOrchestrator` on dedicated server builds.**
- Attach `HostMigrationOrchestrator` to `NetworkManager` or call `HostMigrationOrchestrator.EnsureConfigured(networkManager)`.

## 2. Required `NetworkManager` & `NetworkRules` configuration
- **`NetworkManager` Cookie Scope**: `_cookieScope` defaults to **`CookieScope.LiveWithProcess`** (also valid: `StorePersistently`). Never use `LiveWithConnection` or every player returns with a new `PlayerID`.
- **`NetworkRules` → `HostMigrationRules`** (preset `Unsafe-HostMigration` for prototyping):
  - **`migrateAsHost = true`** (new host starts both server and client).
  - **`sharePlayerCookiesWithPeers = true`** (peers share reconnect cookies so the new host recognizes returning `PlayerID`s). **Security caveat**: any peer holding shared cookies can impersonate a player's reconnect cookie during migration; validate sensitive identity/auth accordingly.
- **`SceneCleanupMode`**: configure `NetworkSceneRules.sceneCleanupModeOnDisconnect` (`Off`, `OnlineOnly`, `All`). **Asset-mutation warning**: calling `networkRules.SetSceneCleanupModeOnDisconnect(mode)` mutates the shared `NetworkRules` ScriptableObject asset — clone first with `var copy = Instantiate(rules); copy.SetSceneCleanupModeOnDisconnect(mode); networkManager.SetNetworkRules(copy);`.

## 3. Transports, automatic migration, and graceful handoff
- Built on `NetworkManager.PromoteToServer()`, `TransferToNewServer()`, `CancelHostMigration()`, and `PreserveClientStateForHostMigration()`.
- Out-of-the-box adapters: **`PurrTransport`** (PurrRelay), **`UDPTransport`**, **`SteamTransport` (P2P)** (`DirectEndpointHostMigrationTransportAdapter` for direct IP/port). **`CompositeTransport` is NOT supported.** Custom transports inherit **`HostMigrationTransportAdapter`** (and optional **`HostMigrationEndpointProvider`**). Note: UDP/Steam adapters mutate transport address/host fields during transfer; in `v1.1.0-preview.1`, `HostMigrationHostingSupport` excludes WebGL clients from hosting.
- **Graceful handoff** (`TryBeginHostHandoff`): requires `READY` from all connected clients before cutover (`Host Handoff Timeout Seconds = 2`, `Committed Recovery Timeout Seconds = 60`, `Handoff Compatibility Id`). Pair with PurrLobby (`GameSession.hostMigration`) / PurrBackend (`PurrServices.lobbies`) so room metadata updates.

## 4. Events, state continuity, and PurrDiction
- **Orchestrator events**: `planSelected`, `beforePromote`, `beforeTransfer`, `migrationCompleted`, **`migrationHostReady`** (wait for this — not `migrationCompleted` — before reading `isHost`/`localPlayer` when `migrateAsHost` is on), `migrationFailed`, `migrationAborted`, `migrationPlayerReady`, `migrationPlayerDeparted`, `migrationRosterCompleted`.
- **Core `NetworkManager` hooks**: `isPromotedHost`, **`isTranferingToNewServer`** (exact PurrNet spelling), `keepClientStateOnFailedHostMigration`, `hostMigrationRejoinTimeout` (`30f`), `isHostMigrationRosterPending`, `ConfirmHostMigrationPlayerDeparture`, `onHostMigrationPlayerReturned`/`Departed`/`RosterSettled`.
- **State continuity pitfall**: the promoted host retains **only what its own client received**. Private scenes, other players' `ownerOnly` data, visibility-hidden objects, and server-only state are **NOT auto-replicated** — checkpoint them or restrict candidates via a deterministic `HostMigrationStrategy`.
- **PurrDiction (`v1.5.0+`)**: promoted host continues its predicted world; hook `PredictionManager.onPromotedToServer` and `IsAwaitingMigrationRejoin(PlayerID)`.

## 5. Verification & anti-patterns
- Test **1 host + >= 2 clients** (crash host + graceful handoff); verify `PlayerID` preservation, single avatar (`PlayerSpawner` waits for promotion in `v1.28.0-beta.5+`), and `migrationRosterCompleted`.
- Anti-patterns: `LiveWithConnection`, `CompositeTransport`, running orchestrator on dedicated servers, mutating shared `NetworkRules` asset directly, non-deterministic `HostMigrationStrategy`, reading `isHost` in `migrationCompleted`.
