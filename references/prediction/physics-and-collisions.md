# Predicted physics, collisions, and projectiles

**Sources**: `client-side-prediction/built-in-components/predicted-transform.md`, `predicted-rigidbody-2d-and-3d.md`, `predicted-physics-callbacks.md`, `predicted-projectile-3d.md`, `predicted-parent.md`, `client-side-prediction/lag-compensation.md`.

- Use `PredictedTransform` for rollback transforms and `PredictedRigidbody` / `PredictedRigidbody2D` for rollback physics; never stack classic `NetworkTransform` or `NetworkRigidbody` on the same Transform.
- **Physics scene & `ServerRelay` traps**:
  - PurrDiction sets **`Physics.simulationMode = SimulationMode.Script` globally**; always query your scene's physics via **`gameObject.scene.GetPhysicsScene()`** (especially with additive `LocalPhysicsMode` scenes).
  - **Raw Unity `Rigidbody` without `PredictedRigidbody` bypasses `ServerRelay` kinematic guards** — wrap every simulated rigidbody in `PredictedRigidbody` / `PredictedRigidbody2D`.
  - For `CharacterController`, do **not** trust `CharacterController.isGrounded` across rollbacks — perform explicit **`SphereCast`** ground checks against the scene physics scene.
- **`PredictedTransform` & `PredictedRigidbody` Inspector options**: configure `FloatAccuracy`, **`Unparent Graphics`** (decouples interpolated visuals cleanly), and **`Character Controller Patch`** when using `CharacterController`.
- **Event Mask vs `PredictedPhysicsCallbacks`**: `PredictedRigidbody` / `PredictedRigidbody2D` only record collision/trigger callbacks enabled in their **Event Mask**; attach **`PredictedPhysicsCallbacks`** for rollback-aware collisions/triggers/controller hits on `CharacterController` or kinematic colliders without `PredictedRigidbody`. Prefer `onPredictedCollision*` / `onPredictedTrigger*` (`>= 1.4.0`, carrying stable `otherId`) over legacy GameObject-only events, which can miss exits on deletion.
- Never retain contact collections past callback scope. Put gameplay mutations in `STATE` and filter SFX/VFX via `PredictedEvent` or verified views.
- `PredictedProjectile3D` requires `PredictedTransform` (no Rigidbody/Collider), supports `SoftCorrection`, exposes `gravity`, `radius`, `isTrigger`, `AddImpulse(Vector3)` (simulation-only), and predicted collision/trigger events. See `Prebuilt/` (`RigidbodyJump`, `RigidbodyKnockback`, `RigidbodyShooter`, `TopDownMovement_RB`, `TopDownMovement_CC`) for reference implementations.
- **Version fixes**: `>= 1.5.0-beta.18` preserves one-way `PlatformEffector2D` pass-through across 2D rollbacks; `v1.5.0` stops relayed `Rigidbody2D` bodies from running ahead; `v1.6.1-beta.2` fixes `PredictedRigidbody` velocity stacking on Unity `6000.3.29+`; `v1.6.1-beta.5` fixes `PredictedRigidbody2D`/first-state bit accuracy; `v1.6.1-beta.6` fixes non-`FullPrediction` jitter; `v1.7.0-beta.2` logs why `hierarchy.Create` rejects prefabs lacking `PredictedIdentity`; `v1.7.0-beta.3` fixes `RigidbodyJump`/`PredictedProjectile3D` scene physics queries.

## Tests
2 remote clients at mismatched FPS, additive `LocalPhysicsMode` scenes, `SphereCast` ground check, trigger exit on deletion, collisions during resimulation, fast projectiles, teleports (`ResetInterpolation`), and pool reuse.
