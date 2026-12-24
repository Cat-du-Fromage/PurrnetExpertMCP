# PredictedHierarchy: authority, IDs, spawning, parenting, and view attachment

Official: `client-side-prediction/{predicted-hierarchy.md,predicted-object-references.md,predicted-visibility.md}`, `built-in-components/{predicted-parent.md,predicted-view-attachment.md,predicted-identity-spawner.md}`.

- Use `predictionManager.hierarchy.Create/Delete` inside the simulated timeline for predicted prefabs (`PredictedPlayerSpawner` for standard player spawning). Every piece with a `PredictedIdentity` has a stable `PredictedObjectID`; use `PredictedComponentID` for a specific component (both support `==`/`!=` in `v1.5.0+`).
- Calling `Create` on a client outside `Simulate` is only a local guess that reconciliation can delete. For responsive spawns, express intent in `INPUT`, validate server-authoritatively, and call `Create` inside `Simulate` (monotonic counters resist extrapolation better than booleans).
- When immediate prediction is unneeded, UI may call a `[ServerRpc]` **outside `Simulate`** so the server executes `hierarchy.Create` authoritatively.
- Never store raw `GameObject`/`Transform`/component pointers in `STATE`. `TryCreateAndGet` returns an immediate-tick reference only; retain the `PredictedObjectID` for future ticks. Use `PredictedHierarchy.onPreSpawn` (`PredictedPreSpawn`) for pre-spawn initialization.
- Use **`PredictedParent`** when reparenting affects rollback simulation state (parent directly to a predicted piece). Use **`PredictedViewAttachment`** (`v1.5.0+`, `Attach`/`Detach`/`Apply`) for view-only graphics pinned to another body's interpolated view.
- Prefer `PredictedGameObject.SetActive(bool)` over `Delete`/`Create` for reversible toggling.
- Predicted visibility is server-controlled (`HideFrom`, `ShowTo`, `ResetVisibility`), separate from classic `NetworkVisibility`; scene predicted objects follow their own lifecycle.
- `NetworkIdentity` inside predicted prefabs mirrors automatically starting in PurrDiction `1.4.0` (`PredictedIdentitySpawner` is `[Obsolete]`); verify version before relying on legacy bridging.

Tests: remote predicted spawn, server rejection, delete/recreate under rollback, pool reuse (`pooled`/`warmupCount`), `PredictedParent` vs `PredictedViewAttachment`, late join, and ownership transfer.
