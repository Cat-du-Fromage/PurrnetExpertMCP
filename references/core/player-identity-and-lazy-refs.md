# PlayerIdentity, SyncLazyRef, and event ordering

**Official sources**: `systems-and-modules/network-identity/playeridentity.md`, `systems-and-modules/network-modules/sync-types/synclazyref.md`, `systems-and-modules/network-manager/connection-and-player-events.md`.

## Quick selection

| Need | API | Caveat |
| --- | --- | --- |
| Find a `PlayerID`'s representation | `PlayerIdentity<T>.TryGetPlayer(playerId, out var player)` | Authenticated player does not guarantee scene load is complete |
| Find the local player | `PlayerIdentity<T>.TryGetLocal(out var player)` | Returns `false` until local `PlayerID` & player object exist |
| Enumerate players | `PlayerIdentity<T>.allPlayers` (`IReadOnlyDictionary<PlayerID, T>`) | Live registry; handle spawn, despawn, pool reset, and reconnect |
| Cross-scene identity reference | `SyncLazyRef<T>` (`where T : NetworkIdentity`) | Deferred resolution; can revert to `null` on despawn/unload |
| Predicted object reference | `PredictedObjectID` / `PredictedComponentID` | Do not mix with classic `SyncLazyRef<T>` |

## Illustrative examples (not compiled in Unity; verify against installed version)

```csharp
// Class representing a player avatar.
public class PlayerPawn : PlayerIdentity<PlayerPawn> { }

// Server-side lookup after resolving PlayerID.
if (PlayerPawn.TryGetPlayer(playerId, out var player))
{
    // Validate permissions on the server before mutating gameplay state.
}
```

```csharp
// Inside a NetworkBehaviour / NetworkIdentity:
private SyncLazyRef<NetworkIdentity> _target = new();

protected override void OnSpawned(bool asServer)
{
    _target.onChanged += OnTargetChanged;
    if (asServer) _target.value = targetIdentity; // Target must already be spawned.
}

protected override void OnDespawned(bool asServer)
{
    _target.onChanged -= OnTargetChanged;
}

private void OnTargetChanged(NetworkIdentity oldValue, NetworkIdentity newValue)
{
    // A null newValue means the target is absent, its scene unloaded, or it despawned.
}
```

`SyncLazyRef<T>` transmits a `GlobalNetworkID` (`SceneID` + `NetworkID`). The **target must already be spawned when assigned**, though recipients may resolve it later once its scene/object arrives. On despawn or scene unload, the resolved value becomes `null` again and re-resolves if it returns.

## Event sequence

`onClientConnectionState == Connected` (transport) → authentication → `onPlayerJoined` / `onLocalPlayerReceivedID` → `onPlayerJoinedScene` (membership) → `onPlayerLoadedScene` (scene ready) → per-identity `OnObserverAdded`. These are **distinct conditions**, not a single synchronous tick. Callbacks with `asServer` fire twice on a listen host. Late subscribers must read `networkManager.players` because past join events are not replayed.

## Tests

Late join, cookie reconnect, scene loaded after `PlayerID` assignment, target in an unloaded scene, target unload/reload, ownership transfer, and host without duplicate initialization.
