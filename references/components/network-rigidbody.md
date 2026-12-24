# NetworkRigidbody and NetworkRigidbody2D

Official: `plug-n-play-components/network-rigidbody.md`, `network-rigidbody-2d.md`, `guides/physics-in-multiplayer.md`.

- Choose `NetworkRigidbody` (3D) or `NetworkRigidbody2D` (2D) for **classic** synchronized physics, not as a replacement for PurrDiction `PredictedRigidbody` / `PredictedRigidbody2D` (rollback/replay).
- Inspector **Owner Auth** sets simulation authority (owner or server). For competitive physics and critical collisions, prefer server authority with input validation; owner auth does not prevent cheating.
- Review version-matched settings (`NetworkRigidbodySettings` / `NetworkRigidbody2DSettings`) before tuning: Interpolation Delay, Prediction Factor, Position/Rotation Strength, Correction Range, and Hard Snap Distance. They interact; avoid arbitrary magic numbers.
- **`NetworkRigidbody2D` specifics**: supports both **Dynamic** and **Kinematic** body types, exposes wrapper properties/methods (`velocity`/`linearVelocity`, `angularVelocity`, `rotation`, `gravityScale`, `AddForce`, `AddForceAtPosition`, `AddTorque`, `MovePosition`, `MoveRotation`), and tunes via `NetworkRigidbody2DSettings`.
- **Teleporting & forced sync**: use `TeleportTo(Vector3, Quaternion)` / `TeleportLocal(Vector3, Quaternion)` (2D overloads on `NetworkRigidbody2D`: `TeleportTo(Vector2, float)` / `TeleportLocal(Vector2, float)`, rotation in degrees) rather than raw transform writes on every peer; subscribe to `onTeleportCorrection` for VFX/camera snap handling, and use **`ForceSyncFor(...)`** when forcing targeted synchronization. (`v1.26.0+` fixed kinematic hard corrections launching adjacent bodies; `v1.26.1+` allows settled non-owned copies to sleep.)
- **Moving parents & large worlds**: use **`SetSoftParent(...)` / `ClearSoftParent()`** for translating/rotating platforms (moving ships/elevators) without rigid Unity reparenting. For origin-shifted large worlds, implement `INetworkRigidbodyPositionTransform` and wire **`SetPositionTransform(...)`** — **caveat**: `SetPositionTransform` is **not retained across pool respawn**, so re-apply it in `OnSpawned` / pool activation.
- Never combine `NetworkTransform` or competing observer movement scripts on the same rigidbody Transform.

Tests: collisions under differing latency/FPS, `SetSoftParent` moving platforms, teleporting, pool respawn with `SetPositionTransform`, 2 clients + dedicated server, and late join.
