# PurrDiction Best Practices

**Primary source** is the [official Best Practices page](https://purrnet.dev/docs/client-side-prediction/best-practices) (`client-side-prediction/best-practices.md` in PurrDocs). Verify symbols against the installed PurrDiction version.

## BP-01 — Store everything that affects future simulation in STATE

- Use struct `INPUT` (`IPredictedData`) and struct `STATE` (`IPredictedData<STATE>`). Implement `Dispose()` and verify packing/math codegen.
- Store position, velocity, rotation, cooldowns, ammo, gameplay/animation modes, combo counters, targets, RNG (`PredictedRandom`), and stable IDs in `STATE`. Copy mutable Inspector parameters into `STATE` if they change at runtime.
- Return a full initial snapshot from `GetInitialState()`. Use `GetUnityState(ref STATE)` and `SetUnityState(STATE)` when Unity components own simulation state not already bridged by built-in predicted components.
- Check `IMath<T>` and `Interpolate` for rotations and nonlinear fields; keep view-only fields out of `STATE`.

## BP-02 — Initialize and restore Unity state explicitly

- Keep predicted state changes on the simulation timeline. For `DeterministicIdentity`, use `SimulationStart()` instead of peer-dependent `Awake`, `Update`, or `OnEnable` mutations.
- Ensure physics state restores cleanly on rewind. Unity physics supports rollback but is not bit-identical across platforms (even with `DeterministicIdentity`).
- Verify every component affecting future ticks restores cleanly after reconciliation.

## BP-03 — Keep Simulate and LateSimulate replay-safe

- Keep irreversible side effects out of replayed simulation: audio, particles, achievements, saves, analytics, HTTP calls, currency grants, notifications, and ordinary RPCs.
- Use `PredictedEvent`, view callbacks (`ViewStart`, `UpdateView`, `LateUpdateView`), or `predictionManager.isVerifiedView` for one-shot effects; make server rewards idempotent.
- Never skip deterministic state mutations under `isCatchingUpFrames` — that diverges replay results.

## BP-04 — Use one object model for predicted gameplay

| Classic mechanism | Predicted gameplay equivalent |
| --- | --- |
| `[ServerRpc]`, `[ObserversRpc]`, `[TargetRpc]` for gameplay | Simulate actions from `INPUT` and restore `STATE` |
| `SyncVar`, `SyncList`, and other Sync Types | Predicted `STATE` fields |
| `Instantiate` and `Destroy` for predicted objects | `predictionManager.hierarchy.Create/Delete` and stable IDs |
| Classic `NetworkTransform` or `NetworkRigidbody` writing the same state | `PredictedTransform`, `PredictedRigidbody`, or `PredictedRigidbody2D` |
| `NetworkAnimator` driving simulation | Drive `Animator` from `UpdateView` |
| `GameObject`, `Transform`, `PredictedIdentity` references in `INPUT`/`STATE` | `PredictedObjectID` / `PredictedComponentID` (supporting `==`/`!=` in `>= 1.5.0`) |

Use classic RPCs/Sync Types only on a separate or mirrored `NetworkIdentity` for chat, lobby, and display names. Starting in PurrDiction `1.4.0`, `NetworkIdentity` inside predicted prefabs mirrors automatically (`PredictedIdentitySpawner` is `[Obsolete]`).

## BP-05 — Use predicted time and randomness

- Use callback `delta`, `PredictedTime`, and `PredictedRandom` (stored in `STATE`).
- Keep `Time.deltaTime`, `Time.time`, `Time.frameCount`, `DateTime.Now`, `Stopwatch`, and `UnityEngine.Random` out of simulation ticks.
- Use `DeterministicIdentity` with `SoftFloat` (`sfloat`, `SVec*`, `SQuat`) or `FixedPoint` (`FP`, `FPVec*`, `FPQuat`, `MathFP`) for strict determinism.

## BP-06 — Validate INPUT on the server

- Collect per-tick continuous input in `GetFinalInput(ref INPUT)` and accumulate frame edges in `UpdateInput(ref INPUT)`. Simulate strictly from recorded `INPUT`.
- Use `SanitizeInput(ref INPUT)` to clamp axes/aim and reject `NaN`/`Infinity`. Enforce cooldowns, range, ammo, stamina, permissions, and hit validation against authoritative server state.
- Clear one-shots (`jump`, `fire`, `interact`) in `ModifyExtrapolatedInput(ref INPUT)` (**called on both client and server in `v1.6.0+`**). Tune Repeat Input Factor carefully against real packet loss.

## BP-07 — Choose the least expensive policy that preserves correctness

- `FullPrediction`: exact rollback for critical interactions.
- `PredictedIfOwned`: full prediction for owner, `ServerRelay` (adaptive relay clock `v1.6.0+`) for remote peers.
- `ServerRelay`: verified server timeline for non-predicted server-driven entities.
- `SoftCorrection`: convergent correction (`SoftCorrectionSettings`) on supported non-critical props; unsupported components and `DeterministicIdentity` fall back silently to `ServerRelay`.
- `PredictedIfOwnedWithSoftFallback`: full owner prediction + soft correction (or relay fallback) for non-owners.

## BP-08 — Manage snapshot memory

- Allocate and dispose `DisposableList<T>`, `DisposableDictionary<K,V>`, **`DisposableHashSet<T>`**, and `DisposableArray<T>` cleanly via `STATE.Dispose()`.
- Avoid shallow copies sharing buffers: use `.Duplicate()` and implement `IDuplicate<T>` on composite states; implement `IEquatable<T>` when equality/delta checks matter.
- Keep physics contact collections strictly within callback lifetime. Use `PredictedPrefab.pooled` and `PredictedPrefab.warmupCount` (`PredictedPrefab.pooling` is `[Obsolete]` in `v1.5.0+`).

## BP-09 — Use stable predicted IDs

- Store `PredictedObjectID` or `PredictedComponentID` for references across rollback/pooling; resolve at use and handle missing lookups.
- Treat `TryCreateAndGet` references as valid for the current tick only.
- Use `PredictedParent` for gameplay rollback reparenting and **`PredictedViewAttachment`** (`v1.5.0+`) for view-only visual attachment.

## BP-10 — Exercise failures

- Test with 2 remote clients + server under latency, jitter, packet loss, ownership transfer, reconnect, host migration (`onPromotedToServer`), teleports, large corrections, late join, spawn/despawn during rollback, pool reuse, and mismatched FPS vs tick rates.
- Profile snapshot size, tick time, corrections, and input redundancy; use `purrdiction-test-matrix.md` and `scripts/guard_predicted_code.py`.
