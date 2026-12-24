# PredictedModule and dynamic modules

**Sources**: `client-side-prediction/predicted-modules/README.md`, `predicted-modules/predicted-timer-module.md`, `flow.md`.

- `PredictedModule` / `PredictedModule<TState>` embeds a modular sub-state and simulation lifecycle (`OnInitialize`, `Setup`, `Simulate`, `LateSimulate`, `UpdateView`, `LateUpdateView`, `OnDisposed`, `onDisposed`) into a `PredictedIdentity` with automatic history, delta packing, and reconciliation — at extra snapshot/CPU/bandwidth cost.
- **Module lookup API on `PredictedIdentity`**: inspect **`modules`**, **`TryGetModule<T>(out T module)`**, and **`GetModules<T>(...)`** on the current tick rather than caching dynamic module references outside `STATE`.
- **Built-in `TimerModule`**: `PurrNet.Prediction.TimerModule : PredictedModule<TimerState>` supports automatic or manual ticking via **`new TimerModule(this, manualTick: true)`** (`StartTimer(float)`, `StopTimer(bool silent = false)`, `TickTimer(float, bool autoStopOnDownTick = true)`, `remaining`, `isTimerRunning`, `predictedViewTimer`, `verifiedViewTimer`, `onTimerEnded`, `onPredictedTimerUpdated_View`, `onVerifiedTimerUpdated_View`).
- **Static modules** created before the first tick (typically in `LateAwake`): must be constructed in the **exact same list and order on every peer**. Never gate static module creation on `isServer` or `isOwner`, or `PredictedModuleRosterMismatchException` halts replication for that identity (`v1.5.0+` replaces static modules on reset re-runs instead of duplicating them).
- **Dynamic modules** created during `Simulate`: their existence is reconciled across rollbacks. They require a public constructor `(PredictedIdentity identity, optional args)`; store any gameplay-affecting runtime parameters in `STATE`, not solely in constructor fields.
- Calling `Dispose()` on a dynamic module during simulation performs reconciled removal and invokes `OnDisposed()` / `onDisposed` (use to clear external listeners). Calling `Dispose()` on a static module is invalid.
- Note: `PredictedModule`'s legacy `world` property is `[Obsolete]` — use `predictionManager`. Do **not** confuse with classic `NetworkModule` (statically declared fields/properties with no rollback history).

## Tests
Roster mismatch detection, `TryGetModule`/`GetModules` across rollbacks, `TimerModule(this, manualTick: true)`, dynamic module create/dispose under rollback, pool reset (`ReleaseStateForPool`), and mismatched client FPS.
