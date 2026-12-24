# Classic StateMachine vs PredictedStateMachine

Official: `plug-n-play-components/state-machine-auto-networked.md`, `client-side-prediction/predicted-state-machine/README.md`, `.../predicted-state-node.md`.

## Classic (`PurrNet.StateMachine.StateMachine`)
- The classic component class is **`PurrNet.StateMachine.StateMachine`** (sealed `NetworkBehaviour` — there is no class named `NetworkStateMachine`), paired with `StateNode` / `StateNode<T>`.
- `StateNode` virtual hooks: `Enter()`, `Enter(bool asServer)`, `StateUpdate()`, `StateUpdate(bool asServer)`, `Exit()`, `Exit(bool asServer)`, `CanEnter()`, `CanExit()`. `StateNode<T>` adds `Enter(T data)` and `Enter(T data, bool asServer)`.
- Controller API on `StateMachine`: `Next([data,] force)`, `NextValid([data])`, `Previous([data,] force)`, `PreviousValid([data])`, `SetState(state[, data][, force])`, `IsCurrentState<T>([out T])`, `AddState`/`InsertState`/`RemoveState`/`RemoveStateAt`, `onStateChanged`, `currentStateNode`, `previousStateNode`.
- Inspector defaults to server auth (`ownerAuth` optional); confirm who may trigger transitions and ensure persistent phase state replicates to late joiners. Configure the state list in the Inspector or via `AddState`.

## Predicted (`PredictedStateMachine`)
- `PredictedStateMachine` + `PredictedStateNode<T>` / `PredictedStateNode<TInput, T>` run on the PurrDiction rollback timeline.
- Exact `PredictedStateNode` hooks: `Enter()`, `Exit()`, `StateSimulate(ref T state, float delta)` (or `StateSimulate(in TInput input, ref T state, float delta)`), `ViewEnter(bool isVerified)`, `ViewExit(bool isVerified)`, `StateUpdateView(T predictedState, T? validatedState)`.
- Keep gameplay transitions replay-safe inside `StateSimulate`; keep audio, VFX, and UI side effects in `ViewEnter`/`ViewExit`/`StateUpdateView`. Do not use classic `StateMachine` as the authoritative source for predicted character simulation.

Test: transitions under packet loss, late join, rollback, state entry side effects (no duplicate sound), and host vs dedicated server behavior.
