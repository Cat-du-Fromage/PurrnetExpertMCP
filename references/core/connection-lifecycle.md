# Connection, player, scene, observation, and host-migration lifecycle

**Official sources**: `systems-and-modules/network-manager/connection-and-player-events.md`, `network-manager/authentication.md`, `network-identity/networkbehaviour.md`, `systems-and-modules/bots.md`, `systems-and-modules/host-migration/events-and-state.md`.

## Sequence and callbacks
1. **Transport state**: `onServerConnectionState` / `onClientConnectionState` (and static `NetworkManager.onAnyServerConnectionState` / `onAnyClientConnectionState`) emit `Connecting`, `Connected`, `Disconnecting`, `Disconnected`. No `PlayerID` is guaranteed yet. Note: `networkManager` is **`null`** in `NetworkBehaviour.Awake()` — subscribe in parameterless `OnSpawned()` (or after manager start) and unsubscribe in `OnDespawned()`.
2. **Authentication & Bots**: On denial, `onAuthenticationDenied(Connection, DenialKind, ByteData?)` fires. On success, `onPlayerJoined(PlayerID player, bool isReconnect, bool asServer)` fires (plus `onLocalPlayerReceivedID(PlayerID)` locally). **Bots** created via `playerModule.CreateBot()` also trigger `onPlayerJoined` with `player.isBot == true` — filter `if (player.isBot)` where human clients are expected. `isReconnect` signals a returning cookie-matched `PlayerID`, not automatic custom-state recovery.
3. **Scenes**: `onPlayerJoinedScene(PlayerID, SceneID, bool asServer)` reports membership; **`onPlayerLoadedScene(PlayerID, SceneID, bool asServer)`** reports load completion (paired with `onPlayerUnloadedScene` / `onPlayerLeftScene`). Wait for `onPlayerLoadedScene` before assuming scene objects exist on that client.
4. **Observation**: `OnObserverAdded(PlayerID[, bool isSpawner])` / `OnObserverRemoved(PlayerID)` run server-side per `NetworkIdentity` to track replication per player.
5. **Disconnect, kick, & host migration**:
   - `onClientDisconnected(ClientDisconnectInfo)` (`v1.26.0+`) exposes `connection`, `reason`, `wasLocalRequest`, and **`wasKicked`** (triggered by `NetworkManager.KickPlayer(PlayerID)`).
   - `onPlayerLeft(PlayerID player, bool asServer)` cleans up per `NetworkSceneRules.sceneCleanupModeOnDisconnect` (`Off`, `OnlineOnly`, `All`).
   - During host migration, track `onHostMigrationPlayerReturned`, `onHostMigrationPlayerDeparted`, `onHostMigrationRosterSettled`, `isPromotedHost`, and `isTranferingToNewServer` (exact PurrNet spelling). See `host-migration.md` & `reconnection-and-late-join.md`.

**Host lifecycle**: `bool asServer` callbacks fire twice on a listen host (once server, once client). Use parameterless `OnSpawned()` for one-time subscriptions or branch explicitly on `asServer`, and unsubscribe symmetrically.

## Validation
Cookie reconnection, server kick (`wasKicked`), bots (`isBot`), late join, scene transitions, visibility gain/loss, host vs dedicated server, host migration, and mid-load disconnect.
