# Classic ColliderRollback vs PurrDiction Lag Compensation

**Sources**: `systems-and-modules/collider-rollback.md`, `client-side-prediction/lag-compensation.md`, `client-side-prediction/security.md`.

## Choose without mixing timelines

| Gameplay architecture | Mechanism | Where hit verdict runs |
| --- | --- | --- |
| Classic `NetworkIdentity` + server-authoritative movement | `ColliderRollback` + `RollbackModule` (`Raycast`, `SphereCast`, `BoxCast`, `CapsuleCast`, overlaps/checks at `preciseTick`) | On the server after validating the client's shot request |
| `PredictedIdentity` with PurrDiction (`>= 1.4.0`) | `ColliderRollback` + `predictionManager.lagCompensation` with `lagCompensationTick` inside `Simulate` | Predicted timeline; authoritative verdict on the server (`v1.5–1.6+` also rewinds relayed targets further to viewer time) |
| Pure unvalidated owner-auth | Neither provides anti-cheat alone | Fix authority before trusting hit detection |

## How PurrNet's `ColliderRollback` works (classic workflow)

- **Zero scene-collider movement**: PurrNet's `RollbackModule` transforms/bends query rays into each recorded collider's historical local space **without moving live Unity colliders** — avoiding physics broadphase rebuilds and side effects on other queries.
1. Attach `ColliderRollback` to target colliders and configure `_storeHistoryInSeconds` (or register explicitly via `RegisterCollider` / `RollbackModule.Register`).
2. The client sends **shot intent** (origin/direction and tick/latency context), never an unverified "I hit player X for 80 damage" verdict.
3. The server validates `RPCInfo.sender`/owner (`info.asServer` on host), ammo, cooldown, plausible shot origin, and clamps the requested rollback window.
4. The server queries `RollbackModule` (`Raycast`, `SphereCast`, `BoxCast`, `CapsuleCast`, `CheckSphere`, etc. in 3D or 2D) at the validated `preciseTick` (in `v1.26.0+`, `RollbackModule.Capture(tick, collider)` supports explicit tick capture and one-sided gap interpolation).
5. Server calculates and applies damage; cosmetic hit effects broadcast separately from the authoritative verdict.

## Anti-patterns

- Trusting client-rendered collision results directly for authoritative damage.
- Mixing classic `NetworkIdentity.rollbackTick` with PurrDiction `lagCompensationTick` (different tick spaces).
- Accepting arbitrarily old client timestamps without bounding max lag compensation.
- Applying gameplay damage inside an `[ObserversRpc]` so "everyone sees the same thing."

## Scenarios to test

Valid 100 ms RTT shot, shot beyond max rollback window, hidden/culled target, scene-changing target, malicious client sending forged ticks, and shots under packet loss. Measure gap between client visual and server verdict.
