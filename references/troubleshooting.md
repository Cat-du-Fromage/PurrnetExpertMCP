# PurrNet Troubleshooting — Decision Tree

First inspect: Unity version, resolved PurrNet and PurrDiction versions/commits, host vs dedicated topology, transport, `NetworkRules`, prefab vs scene identity, logs, and minimal reproduction steps.

## RPC does not arrive

1. Confirm the `NetworkIdentity` is spawned and observed by the recipient.
2. Identify the caller: server, owner client, non-owner client, or host.
3. Check `NetworkRules` and RPC attribute restrictions (`requireOwnership`, `requireServer`, etc.) for the installed version.
4. Confirm direction (`ServerRpc`, `ObserversRpc`, `TargetRpc`) and channel.
5. Add temporary role, `NetworkID`, and timing logs, then verify on a dedicated server + two clients.

## Double execution on host

`OnSpawned(bool asServer)` runs once for server AND once for local client on a host. Do not assume a duplication bug: inspect `asServer`, RPC `runLocally` settings, and event subscription paths.

## Invisible, missing, or duplicated object

1. Confirm the prefab is registered (`NetworkPrefabs`/Addressables) or has a valid scene identity.
2. Check spawn/despawn rules, observer visibility, and `AlwaysIncludeDontDestroyOnLoadScene` for DDOL objects.
3. Check who calls `Instantiate()`/`Destroy()`, how many times, and scene load readiness (`onPlayerLoadedScene`) for late joiners. Note that `UnityProxy.InstantiateDirectlyFromPool` is local-only and does **not** network-spawn objects.
4. Do not invent Mirror-style `Spawn()` calls without checking installed PurrNet APIs.

## Incorrect SyncVar or collection state

1. Check write authority (server vs `ownerAuth`) and visibility (`ownerOnly`).
2. Verify serialization of `T` and call `SetDirty()` after mutating reference-type contents in place.
3. Verify module fields are initialized in field initializers, `Awake`, or `OnInitializeModules` (never swapped after spawn).
4. Test initial value, mutations, ownership transfer, pooling reuse, and late join.

## Network references, delta packing, and ILPP errors

Do not assume arbitrary unspawned `Transform` or `GameObject` references serialize directly; spawned networked hierarchy objects have writers, while cross-scene/deferred refs should use `GlobalNetworkID` or `SyncLazyRef` (and `PredictedObjectID` in PurrDiction `STATE`). For delta packing or unknown type-hash errors, enable `Tools -> PurrNet -> Features -> Debug -> Enable Delta Validator` (`PURR_DELTA_CHECK`) and inspect hashes with `Type Hash Resolver`.

## Jitter, server FPS, and transport performance

1. Attach `StatisticsManager` and check **server FPS** first to separate server/host CPU starvation from network/interpolation jitter.
2. Profile payload sizes, packet drops, and MTU limits in **Bandwidth Profiler** (which can save/load traces for headless builds). When testing degraded networks, note that Network Simulation is compiled out of release builds unless `SIMULATE_NETWORK` is defined (even if `includeInBuild = true`), and simulated latency is per-direction (100 ms ≈ 200 ms RTT).
3. Do not rely on dated 2024 Discord claims about transports: check current official transport docs (`PurrTransport` supports UDP, NAT P2P, and free production **PurrRelay** when linked via `PurrServices` on the Player Builds profile; unlinked profiles use the shared dev relay).

## Editor clones (ParrelSync / Multiplayer Play Mode)

In Unity Multiplayer Play Mode (MPPM), MPPM roles do not drive PurrNet — connections and roles are controlled by `NetworkManager` Start Flags (or explicit `StartServer`/`StartClient`/`StartHost` calls).

## Checking a historical incident

1. Run `python scripts/historical_issues.py "<SYMPTOM>" --project <PROJECT> --json` and follow `references/historical/triage-playbook.md`.
2. Check the official changelog for the **installed version**: https://github.com/PurrNet/PurrNet/blob/release/Assets/PurrNet/CHANGELOG.md
3. Use Stray Help (`docs/changelogs/versions.md`, `docs/QUICK_REFERENCE.md`) only as dated triage hypotheses — never prescribe an old v1.2.x fix as a live bug without current evidence.
