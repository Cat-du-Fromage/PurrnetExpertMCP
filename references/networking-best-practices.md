# Classic PurrNet — technical contract and anti-patterns

Verified sources:
- https://purrnet.dev/docs/systems-and-modules/network-modules/common-pitfalls
- https://purrnet.dev/docs/systems-and-modules/network-manager/network-rules
- https://purrnet.dev/docs/systems-and-modules/remote-procedure-call-rpc
- https://purrnet.dev/docs/systems-and-modules/network-modules/sync-types/syncvar
- https://purrnet.dev/docs/systems-and-modules/network-identity/spawning-and-despawning

**Warning**: These rules apply to the classic `NetworkIdentity` model. For `PredictedIdentity`, read `purrdiction-best-practices.md` before using any Sync Type or RPC.

## Modules: mandatory documented rules

1. Declare `NetworkModule`/`SyncVar`/`SyncList`/`SyncDictionary`/`SyncHashSet`/etc. as **fields or properties** on `NetworkIdentity`/`NetworkBehaviour` (or statically nested modules). Never use `List<SyncVar<T>>`, module arrays, or dynamic module creation.
2. Initialize defaults in declaration, constructor, or `OnInitializeModules()` before network assignment. Never replace a module instance after spawn.
3. Nesting modules into acyclic trees is supported (no cycles `A -> B -> A`). Inspector exposure requires `public` or `[SerializeField]` depending on type.
4. Lifecycle events (`OnSpawned`, `OnOwnerChanged`, `OnDespawned`) and subscriptions must be unsubscribed symmetrically; on a listen host, `bool asServer` callbacks fire twice (once server, once client).
5. `ownerAuth`, `ownerOnly`, send intervals, `onChanged` / `onChangedWithOld`, and advanced sync types (`ValidatedSyncVar`, `SyncBigData`, `SyncAsset`, `SyncFile`, `ReliableDeltaStream`) have distinct semantics — verify each type's contract rather than generalizing.

## RPCs, authority, and events

- `[ServerRpc]` (client → server), `[ObserversRpc]` (to observers), `[TargetRpc]` (to a `PlayerID`). All named constructor arguments are **camelCase** (`channel`, `runLocally`, `requireOwnership`, `bufferLast`, `requireServer`, `excludeOwner`, `excludeSender`, `compressionLevel`, `asyncTimeoutInSec`, `stripCode`, `deltaPacked`, `mtuExceeded`, `immediate`). PurrNet also provides `[Server]`, `[Owner]`, `[Client]`, `[GuardFailureAction]`, `[LocalMode]`, `[ServerOnly]`, and `[StripInClientOnlyBuild]`.
- An RPC is a one-off event, not durable state: use Sync Types or snapshots for late join. `bufferLast: true` retains only the single latest call, never full history.
- `NetworkRules` (`ServerStrict`, `ServerOwner`, `Unsafe`, `Unsafe-HostMigration`, `Unsafe-Persistent`) govern spawn, despawn, ownership, visibility, RPC, scene, addressable, and host migration permissions — **permission to call an RPC never validates interaction range, currency, damage, or cooldowns**.
- **Dedicated server vs listen host**: a dedicated server has no local client, so `[ObserversRpc]` without `runLocally: true` does not execute on the server. Keep authoritative state mutations in explicit server logic and test both host and dedicated builds.

## Spawning, scenes, visibility, and references

- `Instantiate()` / `Destroy()` follow PurrNet `NetworkRules` and `NetworkPrefabs` / `AddressableNetworkPrefabs` / `NetworkScenePrefabs`.
- `PackNetworkIdentity` packs `Transform` / `GameObject` only when on or under a **spawned `NetworkIdentity`** (parent ID + child path). For unspawned or cross-scene references, use `NetworkID` / `GlobalNetworkID` / `SyncLazyRef<T>`.
- Scene management, Addressables (`v1.26.0+` auto-release & `AddressableRules`), `NetworkVisibility`, `NetworkLOD`, `ownerOnly`, pooling (`HierarchyPool.Warmup`), host migration, and cookie reconnection each have dedicated APIs — inspect each subsystem instead of assuming Mirror/NGO behavior.
- Test scene load/unload, late join, disconnect/reconnect, host migration, and sleeping identities with clean event unsubscription.

## Transport, security, and performance

- Verify transport (`UDPTransport`, `WebTransport`, `PurrTransport`, `SteamTransport`, `UTPTransport`, `NakamaTransport`, `EOSTransport`, `CompositeTransport`, `LocalTransport`), platform limits (WebGL cannot open raw UDP), ports, TLS, and NAT. Note `StartClient` transitions `Disconnected` → `Connecting` asynchronously, `LocalTransport` requires starting both server and client, and `v1.27.0` stripped built-in Edgegap auto-setup from `UDPTransport`/`WebTransport`.
- Never embed secrets in client code or repositories; validate auth, rate limits, and gameplay server-side. `Unsafe`/`Everyone` presets are for prototyping only.
- Measure before optimizing using Bandwidth Profiler, DeltaPacker Analysis, `StatisticsManager`, `AdaptiveSyncLevel`, and `NetworkLOD`.
- Respect PurrDiction boundaries: mirrored `NetworkIdentity` components may handle chat/UI/display names around a predicted prefab (`>= 1.4.0`), **never** its reconciled gameplay state.

## Pre-PR review
Verify for every script: exact package + base class + execution side + write authority + state vs event + late join + ownership + serialized references + 2-client test + Inspector config + installed version.
