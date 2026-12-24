# Timeline, hooks, replay, and presentation

**Sources**: `client-side-prediction/flow.md`, `state-handling.md`, `views-and-interpolation.md`, `predicted-identities.md`, `best-practices.md`.

## Tick & frame chronology
Setup / `LateAwake` → `GetInitialState()` (**overwrites `STATE` fields set in `LateAwake`!**) → `SimulationStart()` → input capture (`UpdateInput` / `GetFinalInput` / `SanitizeInput`) → pre-tick snapshot → `Simulate` → predicted physics (`onBeforePhysicsPass` / `onAfterPhysicsPass`) → `LateSimulate` → snapshot & network send → verified receive (`OnVerifiedStateReceived`) & rollback/replay (`onStartingToRollback` / `onRollbackFinished`) → view presentation (`ViewStart`, `UpdateView`, `LateUpdateView`).

## Critical lifecycle caveats
- **`LateAwake` vs `GetInitialState` vs `SimulationStart`**:
  - Any `STATE` field mutated inside `LateAwake()` will be **overwritten by `GetInitialState()`** — initialize `STATE` inside `GetInitialState()` (or `SimulationStart()`).
  - **`SimulationStart()` snapshot caveat**: `SimulationStart()` runs on the first simulated tick; late-joining clients receive an existing verified snapshot rather than re-running `SimulationStart()` from tick 0, so never rely on `SimulationStart()` alone for view setup.
  - **`shouldSkipReplaySpawnInitialization`**: check this flag during spawn initialization to avoid re-running one-time spawn side effects when a spawn is replayed during reconciliation.
- **Replay safety**: `Simulate` and `LateSimulate` execute multiple times for the same tick during reconciliation. Never run audio, particles, `PlayerPrefs`, analytics, HTTP, file I/O, or ordinary RPCs inside simulation. Use `PredictedEvent`, `predictionManager.isVerifiedView`, or view hooks. Never gate state mutations behind `!isCatchingUpFrames`.
- **Unity bridges & reconciliation hooks**: use `GetUnityState(ref STATE)` / `SetUnityState(STATE)` for unbridged Unity components; override **`OnVerifiedStateReceived(ulong tick, in STATE predicted, in STATE verified)`** and **`ModifyRollbackViewState(ref STATE state, float delta, bool accumulateError)`** for custom correction/smoothing logic.
- **View hooks & pooling**:
  - Pair **`ViewStart(STATE viewState, STATE? verified)`** with **`OnViewOwnerChanged(PlayerID? oldOwner, PlayerID? newOwner)`** for ownership-dependent visuals (HUD/camera rigs), alongside `UpdateView` and `LateUpdateView`.
  - For teleports, call `ResetInterpolation()` and **`TeleportViewState(STATE state)`** (`v1.6.1-beta.1+` snaps `PredictedTransform` graphics immediately when `ResetInterpolation` follows a move inside `Simulate`).
  - Handle pool recycling via **`OnAddedToPool()`** and **`OnRemovedFromPool()`**.
- **`StatelessPredictedIdentity` & `StaticPredictedIdentity`**: use `Simulate(float)`, `LateSimulate(float)`, `UpdateView()`, `LateUpdateView()` (legacy `StatelessHeSaid` overloads are `[Obsolete]`).
- **Host migration (`v1.5.0+`)**: hook `PredictionManager.onPromotedToServer` and `IsAwaitingMigrationRejoin(PlayerID)`.

## Tests
Remote non-authority client, 150 ms RTT + jitter, multi-tick resimulation, `shouldSkipReplaySpawnInitialization`, pool `OnAddedToPool`/`OnRemovedFromPool`, `TeleportViewState`/`ResetInterpolation`, and late join.
