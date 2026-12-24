# DeterministicIdentity, deterministic math, and desync policies

**Sources**: `client-side-prediction/deterministic-identity.md`, `flow.md`, `best-practices.md`.

- Inherit `DeterministicIdentity<STATE>` or `DeterministicIdentity<INPUT, STATE>` (`isDeterministic => true`) for strictly bit-reproducible simulation. `Simulate` and `LateSimulate` take **`sfloat delta`** rather than Unity `float`.
- **Deterministic math types bundled in PurrDiction**:
  - **SoftFloat**: `sfloat`, **`MathS`** (deterministic trig/transcendental/arithmetic helpers), `SVec2`, `SVec3`, `SVec4`, `SQuat`.
  - **FixedPoint**: `FP`, **`MathFP`**, `FPUtils`, `FPVec2`, `FPVec3`, `FPVec4`, `FPQuat`.
  - Avoid raw Unity `float` / `Mathf` / Unity Physics in decisive deterministic calculations — `DeterministicIdentity` does **not** make Unity PhysX/Box2D bit-deterministic across platforms.
- `STATE` must be complete and compatible with `IMath<T>` interpolation. Keep initial simulation mutations in `GetInitialState()` / **`SimulationStart()`** (note: `LateAwake` state writes are overwritten by `GetInitialState`).
- Deterministic identities skip per-tick full state snapshots for `FullPrediction`, `ServerRelay`, and `PredictedIfOwned`; instead, tick-salted hashes detect divergence (default **`_desyncCheckIntervalSeconds = 0.25f`** on `PredictionManager`).
- **`DesyncPolicy`** (global on `PredictionManager`, per-identity via `DesyncPolicyOverride`: `Inherit`, `Ignore`, `Report`, `Resync`, `Correct`):
  - `Ignore`: no hashing (zero CPU/bandwidth overhead).
  - `Report`: raises **`onDesyncDetected`** (server) and **`onLocalDesync`** (client) events without automatic recovery.
  - `Resync`: re-baselines the client's entire timeline with a full frame.
  - `Correct`: heals the diverged identity by sending its authoritative state.
- `SoftCorrection` is unsupported on `DeterministicIdentity` and silently falls back to `ServerRelay` on clients.

## Tests
Cross-platform builds (Windows/Linux), identical static construction order, packet loss / full frame rebase, 0/1/5% loss, late join, reconnect, and forced divergence verifying `onDesyncDetected` / `onLocalDesync` and `Report`/`Correct`/`Resync`.
