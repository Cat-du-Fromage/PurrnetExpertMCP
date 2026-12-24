# Workflow D — Predicted Gameplay with PurrDiction

**Precondition**: resolve `dev.purrnet.purrdiction` independently of `dev.purrnet.purrnet` and read `references/purrdiction-best-practices.md` (BP-01 to BP-10). Consult `client-side-prediction/{best-practices,input-handling,state-handling,flow,prediction-policies,views-and-interpolation}.md` as needed, and verify exact signatures against the installed package.

## Phase P0 — Separate input, simulation, state, and view

- **INPUT** (`IPredictedData`): `GetFinalInput` per tick; `UpdateInput` for button edges (`GetKeyDown`); `SanitizeInput` on server + client; `ModifyExtrapolatedInput` to clear one-shot triggers. Never poll Unity `Input` inside replay.
- **STATE** (`IPredictedData<T>`): include every mutable value affecting simulation. Use `GetInitialState`, `GetUnityState`, and `SetUnityState` to snapshot/restore Unity components. Dispose every `DisposableList`/`DisposableDictionary`/`DisposableArray`/`DisposableHashSet` in `Dispose()`.
- **`Simulate` / `LateSimulate`**: keep standard RPCs, analytics, audio, particles, and raw `Instantiate` outside replay. Always use `PredictedHierarchy.Create`/`Delete` (raw `Instantiate` silently fails to sync, and warns in v1.3.3+) and predicted time/randomness.
- **View**: use `UpdateView`, `LateUpdateView`, and `PredictedEvent` for presentation, verifying when effects fire on the verified vs predicted timeline.

## Phase P1 — Topology and prediction policy

Select `PredictedIdentity<STATE>`, `PredictedIdentity<INPUT, STATE>`, `StatelessPredictedIdentity`, `PredictedModule`, or `DeterministicIdentity` as needed. Use `PredictedHierarchy.Create`/`Delete`, `PredictedObjectID` references, `PredictedParent`, and predicted visibility (`HideFrom`/`ShowTo`). Choose `FullPrediction`, `PredictedIfOwned`, `ServerRelay`, or `SoftCorrection` based on ownership, bots, historical interaction, and replay budget. `NetworkIdentity` mirroring on predicted prefabs depends on the installed PurrDiction version (`< 1.4.0` vs `>= 1.4.0`).

## Phase P2 — Minimal integration

Prevent competing writers (`NetworkTransform` vs `PredictedTransform`), undisposed `Disposable*` collections (verify with the Disposable leak checker), peer-conditional static modules, and direct object references recreated during rollback. Check Unity Domain Reload behavior if troubleshooting older `< 1.2.0` PurrDiction installs. See `references/prediction/real-world-recipes.md`, `prediction/predicted-modules.md`, and `prediction/physics-and-collisions.md`.

## Phase P3 — Verify

- **Compile and verify Inspector setup**: `PredictionManager`, physics providers, predicted prefabs, and tick rate.
- **Test A**: one-tick input, client/server reconciliation, and visibility without duplicate audio/VFX/UI effects.
- **Test B**: simulated latency and packet loss, rollback replay, and one-shot input cleared during extrapolation.
- **Test C**: predicted projectile/spawn (`hierarchy.Create`), ownership transfer, parenting, deletion, pooling, Disposable leak check, and late join.
- **Test D**: policy fallback / soft correction, out-of-order packets, tick rate, and mismatched client/server FPS (verify server FPS with `StatisticsManager`).
- Record BP-01 through BP-10 as verified, justified N/A, failed, or unverified. Without Unity execution, maximum evidence is D2.
