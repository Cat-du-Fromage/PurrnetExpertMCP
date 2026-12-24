# Choosing RPCs, Broadcasts, Events, and MTU settings

**Sources**: [Remote Procedure Calls](https://purrnet.dev/docs/systems-and-modules/remote-procedure-call-rpc), [Network Manager](https://purrnet.dev/docs/systems-and-modules/network-manager), [Broadcasts](https://purrnet.dev/docs/systems-and-modules/broadcast), [Bandwidth Profiler](https://purrnet.dev/docs/systems-and-modules/bandwidth-profiler).

## Direction and security

| Need | Mechanism | Controls |
| --- | --- | --- |
| Client requests a purchase | `[ServerRpc]` on `NetworkIdentity` | `requireOwnership` + `NetworkRules`, `info.sender` / `info.asServer` (never `info.sender.isServer` on host), server-side price/stock/cooldown |
| Server notifies observers | `[ObserversRpc]` | Observer visibility, `excludeOwner`/`excludeSender`, `bufferLast` (latest call only) |
| Server responds to one player | `[TargetRpc]` with `PlayerID` | Valid authenticated `PlayerID` who observes the identity (non-observer logs error) |
| Message without `NetworkIdentity` | `Broadcast` (or `PurrMonoBehaviour` `Subscribe`/`Unsubscribe`) | Lifecycle unsubscription, connection vs player scope, payload validation |
| Durable state for late joiners | `SyncVar` / Sync collections | Never reconstruct world state from a chain of buffered RPCs |

**Illustrative snippet (not compiled in Unity)**:

```csharp
[ServerRpc(requireOwnership: false)]
private void RequestAction(RPCInfo info = default)
{
    // Validate info.sender (and info.asServer when checking server context) + gameplay rules.
}

[ObserversRpc(bufferLast: true)]
private void AnnounceState(int value)
{
    // Replays only the latest call; does not replace full durable state.
}
```

All RPC attribute named arguments in PurrNet C# are **camelCase** (`channel`, `runLocally`, `requireOwnership`, `bufferLast`, `requireServer`, `excludeOwner`, `excludeSender`, `compressionLevel`, `asyncTimeoutInSec`, `stripCode`, `deltaPacked`, `mtuExceeded`, `immediate`). Static `[ServerRpc]` has no `NetworkIdentity` context. Use `PurrCompilerFlags.EnterLocalExecution()` / `ExitLocalExecution()` for scoped local-only calls and `RPCModule.onPreProcessRpc` / `onPostProcessRpc` for middleware hooks.

## Delivery, fragmentation, and volume

- `Channel` enum has 4 values: `ReliableOrdered`, `ReliableUnordered`, `UnreliableSequenced`, `Unreliable`.
- `NetworkManager._mtuExceededBehaviour` defaults to **`MTUExceededBehaviour.Fragment`** (`UpgradeToReliable`, `Drop`, `Fragment`). Per-RPC `mtuExceeded: MTUBehaviour.*` overrides it on `Unreliable`, **but is ignored on `UnreliableSequenced`**. Missing unreliable fragments drop the entire message — use `SyncBigData` / `SyncFile` for large transfers.
- `immediate: true` lowers flush latency at the expense of batching; profile before adopting.
- Inspect drops in **Tools → PurrNet → Analysis → Bandwidth Profiler** (`Expired`, `Evicted`, `BudgetExceeded`, `SequencedStale`).

## Reproducible test plan

1. Test host (`info.asServer` check), remote client, dedicated server, non-observer, and unauthorized caller.
2. Simulate packet loss on one-off events; verify whether durable state should be a Sync Type instead.
3. Force oversized payloads (> MTU) on both `Unreliable` and `UnreliableSequenced`; record drops and bytes/s.
4. Test RPCs triggered before auth/scene load/observation completes; never assume the target exists yet.
5. For transforms, rigidbodies, animators, and audio, evaluate built-in PurrNet components before writing per-tick RPCs.
