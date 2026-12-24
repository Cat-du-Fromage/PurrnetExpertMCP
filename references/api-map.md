# Concepts and API map — verified entry points

This is a **concept directory**, not a substitute for verifying signatures in the installed version. See `source-map.md`.

| Need | PurrNet | Verification point |
| --- | --- | --- |
| Network entry & bots | `NetworkManager`, `RawNetManager`, `playerModule.CreateBot()`, transports, `NetworkPrefabs`, `NetworkRules` | `systems-and-modules/network-manager/`, `bots.md` |
| Network script | `NetworkBehaviour`, `NetworkIdentity`, `PlayerIdentity<T>`, `PurrMonoBehaviour` | `systems-and-modules/network-identity/` |
| Server/client/host side | `OnSpawned()` / `OnSpawned(bool asServer)`, `OnEarlySpawn()` | `networkbehaviour.md` + installed source |
| Client-to-server call | `[ServerRpc]` (camelCase named args; check `info.asServer` on host) | `remote-procedure-call-rpc/README.md` |
| Call to observers | `[ObserversRpc]` (`runLocally`, `bufferLast`, `excludeOwner`, `excludeSender`) | same page |
| Targeted call | `[TargetRpc]`, `PlayerID` (receiver must observe identity) | same page |
| Context guards / local | `[Server]`, `[Owner]`, `[Client]`, `[GuardFailureAction]`, `[LocalMode]`, `PurrCompilerFlags` | `code-stripping.md` + installed source |
| Synchronized state | `SyncVar<T>`, `.value`, `.onChanged`, `.onChangedWithOld`, `ValidatedSyncVar<T>` | `sync-types/syncvar.md` |
| Collections & files | `SyncList`, `SyncDictionary`, `SyncHashSet`, `SyncArray`, `SyncQueue`, `SyncBigData`, `SyncAsset`, `SyncFile`, `SyncTextureFile`, `SyncSpriteFile`, `SyncRawFile`, `SyncTextureAsset`, `ReliableDeltaStream` | `network-modules/sync-types/` |
| Built-in components | `NetworkTransform`, `NetworkRigidbody`/`2D`, `NetworkAnimator`, `NetworkAudioSource`, `NetworkBones`, `NetworkReflection`, `PurrNet.StateMachine.StateMachine`, `NetworkOwnershipToggle`, `NetworkServerToggle`, `NetworkLOD`, `PlayerSpawner`, `ColliderRollback` | `plug-n-play-components/` |
| Spawning & Addressables | `Instantiate`, `Destroy`, `NetworkPrefabs`, `AddressableNetworkPrefabs`, `NetworkAddressable`, `UnityProxy.InstantiateDirectlyFromPool` | `spawning-and-despawning/README.md`, `addressables/` |
| Security & rules | `NetworkRules` (`ServerStrict`, `ServerOwner`, `Unsafe`, `Unsafe-HostMigration`, `Unsafe-Persistent`) | `network-rules.md` |
| Host migration | `NetworkManager.HostMigration` (`ClientDisconnectInfo`, `isPromotedHost`) + `dev.purrnet.host-migration` (`HostMigrationOrchestrator`, `HostMigrationTransportAdapter`) | `systems-and-modules/host-migration/` |
| Movement / prediction | `PurrDiction` (`dev.purrnet.purrdiction`, `PredictedIdentity`, `PredictedVisibility` / `AcquireVisibility`) | `client-side-prediction/` |

## Minimal conceptual snippet (not compiled in Unity)

Adapt to your authority rules and installed revision:

```csharp
using PurrNet;

public class ExampleRpc : NetworkBehaviour
{
    [ServerRpc]
    private void RequestAction()
    {
        NotifyObservers();
    }

    [ObserversRpc]
    private void NotifyObservers()
    {
        // Play the visual effect on observing clients.
    }
}
```

Attribute reference: https://github.com/PurrNet/PurrDocs/blob/main/systems-and-modules/remote-procedure-call-rpc/README.md

**Do not** claim this code was compiled. `[ServerRpc]` depends on the object being spawned and `NetworkRules` / `requireOwnership` authorizing the calling client.

## Migration warning

- **Mirror**: Do not use `[Command]` or `NetworkServer.Spawn()`.
- **Unity Netcode for GameObjects**: Do not substitute `NetworkVariable<T>` or `ServerRpcParams`.
- **FishNet**: Do not assume matching ownership methods or callback names without verifying PurrNet source (note `PurrNet/PurrNet-Conversion-Tool`).

## Synchronization guidance

- Gameplay-critical state changes must have clear server authority and validation.
- UI reacts to replicated state; UI is never the source of gameplay truth.
- Design explicitly for late join, disconnect/reconnect, and host migration.
- Separate one-off events (RPCs / `SyncEvent`) from durable state (`SyncVar` / Sync collections).
- PurrNet packs `Transform` and `GameObject` references only when on or under a **spawned `NetworkIdentity`** (parent ID + child path). For unspawned or cross-scene references, use `NetworkID` / `GlobalNetworkID` / `SyncLazyRef<T>` (and `PredictedObjectID` / `PredictedComponentID` in PurrDiction).
