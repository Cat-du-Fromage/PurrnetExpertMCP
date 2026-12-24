# Prediction policies and scopes

**Sources**: `client-side-prediction/prediction-policies.md`, `views-and-interpolation.md`, `flow.md`.

| Policy (`PredictionPolicy`) | Client behavior | Best fit | Risk |
| --- | --- | --- | --- |
| `FullPrediction` | Simulates every local tick + rollback/replay | Local gameplay with exact interactions | Higher CPU & history cost |
| `PredictedIfOwned` | `FullPrediction` for owner, `ServerRelay` for non-owners | Player pawns, vehicles | Non-owner views lag behind local timeline |
| `ServerRelay` | Follows verified server timeline (adaptive relay clock `v1.6.0+`, kinematic RBs on clients) | Server-driven hazards, AI | Visible RTT latency; **raw Unity `Rigidbody` without `PredictedRigidbody` bypasses `ServerRelay` kinematic guard!** |
| `SoftCorrection` | Simulates locally and converges via `SoftCorrectionSettings` (`correctionRate`, `snapPositionThreshold`, `snapRotationThreshold`) without live rollback | Debris, cosmetic props | Not historically exact; never for hit validation |
| `PredictedIfOwnedWithSoftFallback` | `FullPrediction` for owner, `SoftCorrection` (or `ServerRelay` fallback) for non-owners | Smooth remote physics actors where supported | Silent fallback to `ServerRelay` if unsupported |

- `SoftCorrection` requires `supportsSoftCorrection == true` (built-in on `PredictedTransform`, `PredictedRigidbody`, `PredictedRigidbody2D`, `PredictedProjectile3D`). Other identities and `DeterministicIdentity` fall back **silently** to `ServerRelay` on clients.
- `PredictionPolicyScope` cascades policies to descendants and resolves via **`PredictionPolicyScope.ResolveLocalPolicy(...)`** (UI Toolkit `PredictionPolicySource` / `PredictionPolicyDrawer` inspectors in `v1.7.0-beta.1+`).
- Runtime API on `PredictedIdentity`: `SetPredictionPolicy(policy)` (immediate, can be overwritten by later scope changes), `SetPredictionPolicyOverride(policy)` (persistent override), `UsePredictionPolicyScope()` (clears override and re-resolves scope), and `TryGetPredictionPolicyScope(out scope)`.
- Never use `SoftCorrection` to mask non-deterministic `STATE` bugs — fix simulation determinism first.

## Tests
Local vs remote player, props/debris, hitboxes under relayed targets (`v1.5–1.6+` lag compensation), ownership transfer, reparenting across scopes, pool reuse, unsupported soft fallback, and jitter.
