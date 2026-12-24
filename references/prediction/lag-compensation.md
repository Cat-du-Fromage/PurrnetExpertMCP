# Lag compensation and hit validation (PurrDiction)

**Sources**: `client-side-prediction/lag-compensation.md` (`>= 1.4.0`), `systems-and-modules/collider-rollback.md`, `client-side-prediction/security.md`.

- Two distinct tick spaces: classic PurrNet uses `NetworkIdentity.rollbackTick` + `RollbackModule` inside RPCs, whereas PurrDiction `>= 1.4.0` provides **`lagCompensationTick`** inside `Simulate` (plus public helpers **`GetLagCompensationTick`** and **`GetLagCompensationRelayOffset`**) and **`predictionManager.lagCompensation`** (`PredictedLagCompensation`: 3D `Raycast`, `SphereCast`, `BoxCast`, `CapsuleCast`, `SphereOverlap`/`CheckSphere`, `BoxOverlap`/`CheckBox`, `CapsuleOverlap`/`CheckCapsule`, and 2D `Raycast`, `CircleCast`, `BoxCast`, `CapsuleCast`, overlaps/checks, plus `TryResolve`). Never mix the two tick spaces.
- Targets must carry `ColliderRollback` so PurrNet records collider history (queries bend rays into historical local space without moving scene colliders). The server bounds client offset via `Max Lag Compensation Seconds` (default ~`0.15s` in docs), and `PredictionManager` Inspector defaults include **`_maxRelayLagCompensationSeconds = 1f`** and **`_relayViewCoverage = 0.99`**.
- **Relayed target compensation (`v1.5.0`–`v1.6.0+`)**: clients display `ServerRelay` (and non-owner `PredictedIfOwned`) objects behind their local view using an adaptive relay clock. On the server, `predictionManager.lagCompensation` automatically rewinds relayed colliders further to match where the firing client saw them (handled internally via `internal TryGetRelayedLagCompensationTick`; inspect public `GetLagCompensationRelayOffset` if diagnosing offsets).
- Send **shot intent** (`fire`, aim direction / `Quaternion?`) in `INPUT`, never client-claimed hit verdicts or a manual `rollbackTick`. Apply hit damage to `STATE` inside `Simulate`; trigger audio/VFX via `PredictedEvent` or verified views so replays do not duplicate effects.
- `Forward View Offsets` can improve client/server hit alignment on remote targets at extra bandwidth cost.

## Tests
High-RTT shot on moving predicted AND relayed (`ServerRelay`/`PredictedIfOwned`) targets, forged offset, hidden/culled target, target despawned before impact, 2D and 3D hitscan, and late join.
