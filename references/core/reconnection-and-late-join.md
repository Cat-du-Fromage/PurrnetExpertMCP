# Reconnection, session recovery, and late join — end-to-end guide

**Official sources**: `systems-and-modules/network-manager/connection-and-player-events.md`, `network-manager/network-rules.md`, `systems-and-modules/host-migration/events-and-state.md`, `systems-and-modules/network-modules/sync-types/synclazyref.md`.

## 1. Preserving `PlayerID` across reconnects (Cookie Scope)
`NetworkManager._cookieScope` defaults to **`CookieScope.LiveWithProcess`**. Available `CookieScope` values:
- `LiveWithConnection`: cookie discarded on disconnect — reconnecting client receives a **new `PlayerID`**.
- **`LiveWithProcess`** *(default)*: cookie persists for the app process — reconnecting within the same launch restores the original `PlayerID`.
- **`StorePersistently`**: cookie persists in system `PlayerPrefs` — restores `PlayerID` even after app restart/crash.
- On reconnect, `onPlayerJoined(PlayerID player, bool isReconnect, bool asServer)` fires with **`isReconnect == true`**. PurrNet restores the `PlayerID`, not custom server dictionaries — rebind the player's pawn, ownership, and session state explicitly.

## 2. Handling disconnects, kicks, and scene cleanup
- Subscribe to **`NetworkManager.onClientDisconnected(ClientDisconnectInfo info)`** (`v1.26.0+`):
  - `info.reason` (`DisconnectReason`), `info.wasLocalRequest`, and **`info.wasKicked`**.
  - **Never auto-reconnect** when `info.wasKicked` or `info.wasLocalRequest` is `true`; display a clear reason in UI.
- Configure disconnect cleanup in `NetworkRules`:
  - `NetworkSceneRules.sceneCleanupModeOnDisconnect` (`SceneCleanupMode`: `Off`, `OnlineOnly`, `All`). **Asset-mutation warning**: if changing it at runtime via `SetSceneCleanupModeOnDisconnect(mode)` (`v1.27.0+`), clone first (`var copy = Instantiate(rules); copy.SetSceneCleanupModeOnDisconnect(mode); networkManager.SetNetworkRules(copy);`) so you do not mutate the shared ScriptableObject asset.
  - `SpawnRules.despawnIfOwnerDisconnects` and `cleanupSpawnedObjects`: disable `despawnIfOwnerDisconnects` (or pause/transfer ownership) if reconnecting players should reclaim their existing pawn.
- During Host Migration, wait for `onHostMigrationPlayerReturned` / `onHostMigrationRosterSettled` (and `PredictionManager.IsAwaitingMigrationRejoin(PlayerID)` in PurrDiction `v1.5.0+`) before permanently removing absent players.

## 3. Late-join & rejoin state hydration
- **Durable state first**: replicate world/player state through `SyncVar<T>`, `SyncList`/`SyncDictionary`/`SyncHashSet`, `SyncBigData`/`SyncFile`, or PurrDiction `STATE` — PurrNet sends current state automatically when a late joiner observes the identity.
- **`OnSpawned()` / `OnSpawned(bool asServer)` & `OnObserverAdded(PlayerID)`**: initialize local visuals from current SyncVar values in `OnSpawned`, and use server-side `OnObserverAdded` only for targeted per-observer catch-up payloads.
- **`[ObserversRpc(bufferLast: true)]`**: replays **only the single latest call** to late joiners; safe for simple latest-state broadcasts (e.g., world seed or match phase), never for reconstructing multi-step event history.
- **Cross-scene references**: use **`SyncLazyRef<T>`** (`GlobalNetworkID`) so references resolve once the target's scene loads and handle `null` cleanly during unload/reconnect.

## 4. Rejoining via PurrLobby / PurrBackend
- Store active lobby/room ID and re-query `PurrServices.lobbies` (or PurrLobby) to obtain the current relay room / host endpoint (especially after host migration), re-authenticate, and call `StartClient()`.

## 5. Anti-patterns & tests
- Never rely on unbuffered ephemeral RPCs for join-in-progress state, never assume stable `PlayerID` under `LiveWithConnection`, never mutate a shared `NetworkRules` asset at runtime, and never loop blind reconnects when `wasKicked == true`.
- Test: late join mid-match, disconnect + reconnect within process, process kill + `StorePersistently` rejoin, server kick (`wasKicked`), scene unload/reload, and host migration rejoin.
