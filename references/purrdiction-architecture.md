# PurrDiction — architecture, lifecycle, policies, and version gates

Consult `client-side-prediction/` in PurrDocs (`https://purrnet.dev/docs/client-side-prediction`). Summarizes critical contracts through PurrDiction `v1.6.0` stable / `v1.7.0-beta.3` dev.

## Simulation cycle & scenes

1. **Input**: sample tick input in `GetFinalInput(ref INPUT)`, accumulate frame edges in `UpdateInput(ref INPUT)`, validate in `SanitizeInput(ref INPUT)`, and clear one-shots in `ModifyExtrapolatedInput(ref INPUT)` (**called on both client and server in `v1.6.0+`**). Under heavy packet loss, PurrDiction recovers reliably via full frames.
2. **Tick**: snapshot → `Simulate` → predicted physics (`Physics.simulationMode = Script` globally; query `gameObject.scene.GetPhysicsScene()`) → `LateSimulate` → snapshot & network. Never put `PredictionManager` in DDOL or call `MoveGameObjectToScene`; use additive `LocalPhysicsMode`.
3. **Reconciliation**: receive verified state (`OnVerifiedStateReceived`), roll back, replay, and restore Unity components (`GetUnityState`/`SetUnityState`).
4. **View**: `ViewStart`, `UpdateView(viewState, verified)`, `LateUpdateView`, `ResetInterpolation()`, `TeleportViewState(state)`. Profile via **Tools → PurrDiction → Analysis → Profiler**.

## Data, identities, and modules

- Bases: `PredictedIdentity<INPUT, STATE>`, `PredictedIdentity<STATE>`, `StatelessPredictedIdentity` (`Simulate(float)`/`UpdateView()`), `StaticPredictedIdentity`, `DeterministicIdentity<STATE>` / `<INPUT, STATE>`.
- `PredictedModule<STATE>` (e.g., `TimerModule(this, manualTick: true)`): static modules must be constructed in identical order on all peers (`PredictedModuleRosterMismatchException`); dynamic modules require a public ctor `(PredictedIdentity, optional args)`.
- `DeterministicIdentity`: bit-stable **`SoftFloat`** (`sfloat`, `MathS`, `SVec2..4`, `SQuat`) or **`FixedPoint`** (`FP`, `MathFP`, `FPVec2..4`, `FPQuat`); `SimulationStart()` (not `Awake`). Does **not** make Unity physics deterministic.

## Policies (`PredictionPolicy`)

| Policy | Client timeline | Recommendation |
| --- | --- | --- |
| `FullPrediction` | Local future tick + verified rollback | Critical exact interactions |
| `PredictedIfOwned` | Full for owner / `ServerRelay` for non-owners | Controlled pawns & vehicles |
| `ServerRelay` | Verified server timeline (adaptive relay clock `v1.6.0+`) | Server-controlled hazards/AI |
| `SoftCorrection` | Converges without live rollback (`SoftCorrectionSettings`) | Non-critical props (`supportsSoftCorrection`) |
| `PredictedIfOwnedWithSoftFallback` | Full for owner / `SoftCorrection` (or `ServerRelay`) for non-owners | Smooth remote actors where supported |

Never use `SoftCorrection` for hit validation. Raw Unity `Rigidbody` without `PredictedRigidbody` bypasses `ServerRelay` kinematic guards. Scope resolution: `PredictionPolicyScope.ResolveLocalPolicy`, `SetPredictionPolicy`, `SetPredictionPolicyOverride`, `UsePredictionPolicyScope`.

## Spawning, hierarchy, references, and visibility

- Use `predictionManager.hierarchy.Create/Delete` (`SameInstance`, `TryGetRootId`) and `PredictedPlayerSpawner`. Store `PredictedObjectID`/`PredictedComponentID` (`==`/`!=` in `v1.5.0+`). Use `PredictedParent` for rollback reparenting and **`PredictedViewAttachment`** (`>= 1.5.0-beta.25`, requires Graphics child) for view-only pinning.
- `NetworkIdentity` mirroring `>= 1.4.0`: automatic (`PredictedIdentitySpawner` `[Obsolete]`).
- Predicted visibility (`HideFrom`, `ShowTo`, `ResetVisibility`, `AcquireVisibility` `IDisposable`): tracks **both dynamic (`hierarchy.Create`, 2s then destroy/pool) and scene-placed objects** (deactivated indefinitely without `Destroyed()`; asset stays in client build).
- Pooling (`v1.5.0+`): `PredictedPrefab.pooling` is `[Obsolete]` — use `pooled` & `warmupCount`.

## Physics, lag compensation, and host migration

- Defaults: `_maxRelayLagCompensationSeconds = 1f`, `_relayViewCoverage = 0.99`, `_desyncCheckIntervalSeconds = 0.25f`.
- Lag compensation (`>= 1.4.0`): `ColliderRollback` + `predictionManager.lagCompensation` + `lagCompensationTick` (`GetLagCompensationTick` / `GetLagCompensationRelayOffset`; relayed targets rewound automatically in `v1.5–1.6+`).
- Memory: `DisposableList`/`Dictionary`/`HashSet`/`Array`, `IDuplicate<T>`, `STATE.Dispose()`.
- Host migration (`v1.5.0+`): `PredictionManager.onPromotedToServer` & `IsAwaitingMigrationRejoin(PlayerID)`. UI Toolkit inspectors in `v1.7.0-beta.1+`.
