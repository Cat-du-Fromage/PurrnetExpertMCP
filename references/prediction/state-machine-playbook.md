# PredictedStateMachine / PredictedStateNode — playbook

**Sources**: [State Machine](https://purrnet.dev/docs/client-side-prediction/predicted-state-machine), [Predicted State Node](https://purrnet.dev/docs/client-side-prediction/predicted-state-machine/predicted-state-node), [Flow](https://purrnet.dev/docs/client-side-prediction/flow), [Best Practices](https://purrnet.dev/docs/client-side-prediction/best-practices).

## Do not confuse classic and predicted state machines

- **`PurrNet.StateMachine.StateMachine`** (classic PurrNet — there is no class named `NetworkStateMachine`) replicates state on `NetworkBehaviour` `StateNode`s with `Enter(bool asServer)` / `Exit(bool asServer)` / `StateUpdate(bool asServer)`.
- **`PredictedStateMachine`** (`PredictedIdentity<PredictedStateMachine.SMState>`) runs on the PurrDiction rollback timeline (`Next()`, `Previous()`, `SetState(int)` / `SetState(IPredictedStateNodeBase)`, `GetStateId`, `onStateChanged`).
- Exact **`PredictedStateNode<T>`** and **`PredictedStateNode<TInput, T>`** hooks:
  - **Active-state simulation** (called ONLY when this node is active; replay-safe, no audio/RPCs/saves): `Enter()`, `Exit()`, `StateSimulate(ref T state, float delta)` or `StateSimulate(in TInput input, ref T state, float delta)`.
  - **Active-state presentation**: `ViewEnter(bool isVerified)`, `ViewExit(bool isVerified)`, `StateUpdateView(T predictedState, T? validatedState)`.

## Critical trap: inactive `PredictedStateNode`s STILL tick base hooks!

Because `PredictedStateNode` inherits from `PredictedIdentity`, **an inactive state node STILL executes `Simulate(...)`, `UpdateView(...)`, and `GetFinalInput(...)` every tick/frame!**
- Put state-specific logic strictly inside **`StateSimulate`** and **`StateUpdateView`** (which `PredictedStateMachine` gates to the active node) — **never** override base `Simulate` or `UpdateView` for active-only state behavior unless you intentionally want background ticking across all states.

## Responsibility sketch (pseudo-code)

```text
States: Idle -> Move -> Jump -> Land
INPUT: move axis + jump edge accumulated in UpdateInput
STATE: activeMode, jumpTicks, velocity, lastInteraction
In StateSimulate: update STATE deterministically; call machine.SetState(...) on the simulated timeline
In ViewEnter / ViewExit / StateUpdateView: drive Animator, VFX, and SFX
On rollback: PurrDiction restores prior state and replays transitions with no duplicate SFX/rewards
```

- Notice `PredictedStateNode<TInput, T>` passes `in TInput input` to `StateSimulate(in TInput input, ref T state, float delta)`.
- Any dynamic `PredictedModule` created by a state node must be created/disposed inside simulation and respect predicted module rules.
- Never let local Animator state alone decide server collisions or cooldowns.

## Tests

Chained attacks, rapid `Idle → Jump → Land` transitions, verifying inactive nodes do not leak mutations from base `Simulate`/`UpdateView`, rollback across `Enter`/`Exit`, FPS lower than tick rate, multi-pass tick replays, late join mid-state, pool reset, and ownership transfer.
