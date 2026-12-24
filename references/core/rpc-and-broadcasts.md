# RPCs, run-context guards, and Broadcasts

**Official sources**: `systems-and-modules/remote-procedure-call-rpc/README.md`, `generic-rpc.md`, `static-rpc.md`, `awaitable-rpc.md`, `fully-local-rpc.md`, `pre-post-processors.md`, `systems-and-modules/broadcast.md`.

## Decision
- **`[ServerRpc]`** (`ServerRpcAttribute`): client intent → server; always enforce server-side gameplay validation (never trust client-computed damage/currency). **Listen-host trap**: on a host calling from its own client, **`info.sender.isServer` is `false`** — check **`info.asServer`** instead. **Static `[ServerRpc]`** has no `NetworkIdentity` context (cannot check per-object ownership/observers).
- **`[ObserversRpc]`** (`ObserversRpcAttribute`): server → observers of the identity (subject to `NetworkRules`). On a dedicated server there is no local client, so the body does not run on the server unless `runLocally: true` is set or server logic runs separately.
- **`[TargetRpc]`** (`TargetRpcAttribute`): sends to a targeted `PlayerID`. Targeting a non-observer of an instance RPC logs an error. `bufferLast: true` replays only the single latest call for late joiners.
- **Broadcast**: stateless message without a `NetworkIdentity` (`SendToServer`, `SendToAll`, `Send`, `SendToScene`, `Subscribe`/`Unsubscribe`); distinguish connection-scoped (pre-auth) vs player-scoped (`PlayerID`) broadcasts. For non-`NetworkIdentity` MonoBehaviours that need clean manager hooks, inherit **`PurrMonoBehaviour`** and override `Subscribe(NetworkManager, bool asServer)` / `Unsubscribe(NetworkManager, bool asServer)`.

## Exact attribute parameters (camelCase in C#)
All RPC attribute constructor parameters are **camelCase** (PascalCase named arguments will not compile):
- **`[ServerRpc]`**: `channel`, `runLocally`, `requireOwnership` (default `true`), `compressionLevel`, `asyncTimeoutInSec` (default `5f`), `stripCode` (`StripCodeModeOverride`), `deltaPacked`, `mtuExceeded` (`MTUBehaviour`), `immediate`.
- **`[ObserversRpc]`**: `channel`, `runLocally`, `bufferLast`, `requireServer` (default `true`), `excludeOwner`, `excludeSender`, `compressionLevel`, `asyncTimeoutInSec`, `deltaPacked`, `mtuExceeded`, `immediate`.
- **`[TargetRpc]`**: `channel`, `runLocally`, `bufferLast`, `requireServer` (default `true`), `compressionLevel`, `asyncTimeoutInSec`, `deltaPacked`, `mtuExceeded`, `immediate`.
- **Additional attributes & hooks**: `[Server]`, `[Owner]`, `[Client]` (run-context guards controlled by `[GuardFailureAction(GuardFailureActionOverride.*)]`), `[LocalMode]` (skips RPC dispatch and executes locally), `PurrCompilerFlags.EnterLocalExecution()` / `ExitLocalExecution()` (scoped local-only execution), `RPCModule.onPreProcessRpc` / `onPostProcessRpc` (pre/post-processors), `[ServerOnly]`, `[StripInClientOnlyBuild]`.
- Static, generic, awaitable (`Task`/`UniTask`), and coroutine (`IEnumerator`) RPCs are supported via IL post-processing.

**PurrDiction**: Never fire an ordinary RPC from `Simulate` during replay. A UI `[ServerRpc]` outside simulation may ask the server to create a predicted object (`references/prediction/hierarchy-and-parenting.md`).

## Tests
Latency/loss on `ReliableOrdered`/`ReliableUnordered` vs `Unreliable`/`UnreliableSequenced`, non-observer delivery, host `info.asServer` vs `info.sender`, dedicated server, and late join; profile frequent RPCs in Bandwidth Profiler.
