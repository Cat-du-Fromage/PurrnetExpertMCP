# Operational recipes — PurrNet Expert

Each recipe follows: **expected outcome → inspect → implement → verify**. Source URLs live in `source-map.md`.

## A. Implementing a multiplayer feature (inventory, health, loot, doors)

**Outcome:** two remote clients observe consistent state; forged client requests cannot corrupt server state; late join matches current world state.

1. Inspect existing Unity scripts, `NetworkIdentity` / ownership, `NetworkRules`, transport, and installed package version.
2. Separate **client intent** (`[ServerRpc]`), **server validation & authoritative state**, **durable replication** (`SyncVar` / Sync collections), and **cosmetic feedback** (views / `[ObserversRpc]`).
3. Verify local signatures (`SyncVar<T>`, camelCase RPC params, payload serialization) in the installed package.
4. Isolate server gameplay validation: verify range, cooldown, inventory, and permissions server-side.
5. Test owner, non-owner, host, 2 remote clients, late join, and malformed/unauthorized RPC calls.

**Common failure:** copying a Mirror pattern (`[Command]` / `NetworkServer.Spawn`) or passing an unspawned `GameObject` across scenes instead of `NetworkID` / `SyncLazyRef<T>`.

## B. Debugging an RPC or SyncVar that "doesn't work"

**Outcome:** reproduced root cause, minimal fix, verified with the same test scenario.

1. Record exact PurrNet version, caller/receiver logs, spawn state, owner, transport, and `NetworkRules`.
2. Check `references/troubleshooting.md`; for historical incidents, verify the fix version against the installed package.
3. For RPCs: verify direction, camelCase attribute parameters (`requireOwnership`, `requireServer`, `runLocally`), payload serialization, object spawned state, observer membership, and host vs dedicated server behavior.
4. For SyncVars: verify write authority, module initialization (`OnInitializeModules`), observer membership, value mutation, and late join.
5. Change one variable at a time and verify before/after with observable logs or counters.

## C. Converting single-player code to multiplayer

**Outcome:** cleanly separated intent, authoritative logic, replicated durable state, and local-only presentation.

1. Identify shared authoritative state vs local-only concerns (input, camera, HUD, non-critical VFX).
2. Preserve gameplay API boundaries where practical and isolate network entry points.
3. Avoid per-frame state sync when a built-in component (`NetworkTransform`, `NetworkRigidbody`, `NetworkAnimator`, `StateMachine`) or Sync Type suffices.
4. Test non-owner clients, desync cases, scene transitions, and reconnects.

## D. Moving from listen host to dedicated server

**Outcome:** a headless server creates and runs the world with no local client; two remote clients play; server shuts down cleanly.

1. Inspect `StartFlags`, transport, ports, `isHost` assumptions, client-only scripts (`NetworkServerToggle`), and `[ObserversRpc]` calls that mistakenly mutate server state.
2. Separate server logic (`if (asServer)`, `isServer`, intentional `runLocally: true`), consider Project Settings → **Client Only Builds** (`PURRNET_CLIENT_ONLY_BUILDS` / `[StripInClientOnlyBuild]`) if dedicated-only.
3. Test **locally first** (headless server + 2 clients), then transport/infra, then matchmaking.
4. Keep internal bind port distinct from any hosting provider's external mapped port (note `v1.27.0` stripped built-in Edgegap auto-setup from `UDPTransport`/`WebTransport`).

Read `dedicated-server.md`. For Edgegap deployment, load `edgegap-purrnet` when installed.

## E. PurrDiction and client-side prediction

**Outcome:** responsive local controls, authoritative server state, smooth interpolated views, and replay-safe rollbacks.

1. Confirm **PurrDiction (`dev.purrnet.purrdiction`) is installed** and record its exact version.
2. Read `references/purrdiction-best-practices.md` (BP-01..BP-10), `purrdiction-architecture.md`, and installed C# signatures.
3. Separate `INPUT`, `STATE`, deterministic `Simulate`, Unity bridges (`GetUnityState`/`SetUnityState`), and views (`UpdateView`/`LateUpdateView`/`PredictedEvent`).
4. Test under simulated latency/loss with 2 remote clients and late join; compare server verified state vs client view.

## F. Migrating from Mirror, NGO, or FishNet

**Outcome:** feature migrated with equivalent authority and gameplay rules, not mechanical renaming.

1. Map commands/RPCs, network variables, lifecycle hooks, ownership, and spawning to PurrNet equivalents (note `PurrNet/PurrNet-Conversion-Tool` supports FishNet out of the box).
2. Confirm exact PurrNet signatures in installed source and `getting-started/converting-to-purrnet/`.
3. Migrate one vertical slice, compile, then remove legacy netcode packages once unused.
4. Test authority, serialization, transports, and late join.

## Hand-off template

- Exact environment, package versions, and evidence level (`P0`–`P6`).
- Modified files and rationale.
- Required scene/prefab/`NetworkManager`/`NetworkRules` Inspector setup.
- Completed tests (steps + observed results) and remaining unverified tests.
- Source URLs/commits, caveats, and security decisions.
