# PredictedHierarchy, pieces, spawning, PredictedParent, and PredictedViewAttachment

**Sources**: `client-side-prediction/predicted-hierarchy.md`, `predicted-object-references.md`, `built-in-components/predicted-parent.md`, `built-in-components/predicted-view-attachment.md`, `built-in-components/predicted-identity-spawner.md`, `best-practices.md`.

- Create and delete predicted objects inside simulation via **`predictionManager.hierarchy.Create` / `TryCreate` / `TryCreateAndGet` / `Delete(PredictedObjectID?)` / `Delete(PredictedIdentity)` / `Delete(GameObject)`** (and `PredictedPlayerSpawner` for player avatars). Never use classic `Instantiate`/`Destroy` inside predicted simulation.
- A **piece** is a GameObject with a `PredictedIdentity` inside a predicted prefab. Store **`PredictedObjectID`** or **`PredictedComponentID`** (`==`/`!=` in `v1.5.0+`) in `STATE` — never raw `GameObject`/`Transform` pointers — and resolve via `TryGetGameObject`, `TryGetComponent<T>`, `TryGetIdentity`, **`TryGetRootId(pieceId, out rootId)`**, and **`SameInstance(a, b)`**.
- For locally responsive spawning, drive `hierarchy.Create` from `INPUT` inside `Simulate` (prefer a monotonic counter over a bool for rapid one-shot spawns). Calling `Create` directly from client UI outside `Simulate` is speculative and vanishes on reconciliation.
- Accepted non-predicted alternative: a UI button sends `[ServerRpc]` on an authorized classic/mirrored `NetworkIdentity` (outside `Simulate`) and the server calls `hierarchy.Create` (visible after RTT).
- Use `PredictedGameObject.SetActive(bool)` for reversible toggle; `Delete` removes the piece. Hook pre-spawn setup via `PredictedHierarchy.onPreSpawn` (`PredictedPreSpawn`); `[PredictionUnsafe]` flags non-rollback-safe APIs.
- **Gameplay reparenting (`PredictedParent`) vs view-only attachment (`PredictedViewAttachment`)**:
  - Add **`PredictedParent`** when reparenting affects rollback simulation state (`RefreshParentLink`). **Caveats**: reparenting a **dynamic Rigidbody** under a moving parent breaks Unity physics stability (switch to kinematic while attached or use joints), and **non-uniform parent scale** can skew child transforms/colliders across rollbacks.
  - Add **`PredictedViewAttachment`** (`>= 1.5.0-beta.25`, `Attach(Transform[, pos, rot])`, `Detach()`, `Apply()`, `isAttached`) to pin visual graphics to another predicted body's interpolated view without rollback parenting overhead — **requires a separate `Graphics` child / unparented graphics setup** on the predicted transform.
- **Mirrored `NetworkIdentity` for chat/UI**: in PurrDiction **`>= 1.4.0`**, mirroring is automatic (`PredictedIdentitySpawner` is `[Obsolete]`) and follows server-verified predicted topology, ownership, and visibility.

## Tests
Speculative spawn rejected by server, pooled projectile rollback, `SameInstance`/`TryGetRootId`, `PredictedParent` dynamic RB/scale handling, `PredictedViewAttachment` graphics pinning, ownership transfer, late join, and hidden visibility.
