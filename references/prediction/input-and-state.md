# INPUT, STATE, validation, and extrapolation

**Sources**: `client-side-prediction/input-handling.md`, `state-handling.md`, `security.md`, `flow.md`, `predicted-identities.md`.

- **Architecture rule**: **do NOT make your Unity Input Handler MonoBehaviour itself a `PredictedIdentity`** — keep input reading in a plain local component or inside the controlled `PredictedIdentity<INPUT, STATE>`'s `UpdateInput`/`GetFinalInput`.
- `PredictedIdentity<INPUT, STATE>` collects per-tick continuous input in `GetFinalInput(ref INPUT)` **once per tick**; frame-level button edges (`GetKeyDown` / `WasPressedThisFrame`) must be accumulated in `UpdateInput(ref INPUT)` between ticks so presses are not lost.
- **Compact & nullable `INPUT` fields**: `INPUT` is an `IPredictedData` struct and `STATE` is an `IPredictedData<STATE>` struct. Prefer **nullable fields** (e.g., `Quaternion? cameraRotation` or `Vector2? move`) when inputs are sparse so unchanged/absent fields delta-pack tightly and distinguish "missing" vs "zero/released". Pass camera aim/rotation in `INPUT` rather than reading `Camera.main` inside `Simulate`.
- Store in `STATE` every value affecting future ticks (position, velocity, cooldown, ammo, mode, `PredictedRandom`, stable IDs). Keep Inspector settings constant or copy mutable parameters into `STATE`.
- `SanitizeInput(ref INPUT)` clamps movement, aim, and magnitudes and rejects non-finite values (`NaN`/`Infinity`). Still validate cooldowns, resources, ownership, range, speed, and permissions against authoritative server state — well-formed input is not automatically legitimate.
- **Extrapolation & packet loss**:
  - `ModifyExtrapolatedInput(ref INPUT)` clears one-shot actions (fire, jump, interact) when missing inputs are extrapolated. **Starting in PurrDiction `v1.6.0`, the server also invokes `ModifyExtrapolatedInput` when extrapolating missing/skipped client inputs.**
  - **Repeat Input Factor**: redundant inputs sent per packet scale with packet loss (`Repeat Input Factor` multiplies redundant tick coverage; too low stalls remote actors under loss, too high adds bandwidth and overshoot). Under heavy packet loss, PurrDiction automatically recovers via reliable full-frame delivery.
  - Note: `PredictionManager.inputHistorySystems` (`>= 1.4.0`) tracks how many identities record input history.
- Inside `Simulate(INPUT input, ref STATE state, float delta)`, never read `UnityEngine.Input`, `PlayerInput`, `Camera.main`, frame state, or RPCs — depend solely on `INPUT`, `STATE`, and predicted systems.
- Implement `GetInitialState()` for full initial snapshots and `GetUnityState`/`SetUnityState` for Unity component state not covered by built-in predicted bridges.

## Tests
Press/release between ticks, nullable camera `Quaternion?` input, dropped packet carrying a one-shot fire input, heavy packet loss full-frame recovery, forged `NaN`/out-of-range inputs, server extrapolation (`v1.6.0+`), rollback, late join, and policy changes.
