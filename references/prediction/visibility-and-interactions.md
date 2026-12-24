# Predicted visibility and multi-identity interactions

**Sources**: `client-side-prediction/predicted-visibility.md` (`>= 1.3.0`), `multi-identity-interactions.md`, `predicted-state-machine/README.md`, `predicted-state-machine/predicted-state-node.md`, `built-in-components/predicted-parent.md`.

## Predicted visibility
- Distinct from classic `NetworkVisibility`. Server-only API on `PredictionManager`: **`HideFrom(PlayerID, PredictedObjectID)`**, **`ShowTo(PlayerID, PredictedObjectID)`**, **`ResetVisibility(PlayerID, PredictedObjectID)`**, and **`AcquireVisibility(PlayerID, PredictedObjectID)`** (returns an `IDisposable` visibility lease).
- **Dynamic AND scene-placed predicted objects ARE tracked and hidden**:
  - `hierarchy.Create` objects wait ~2s after hide, then destroy/pool on the client.
  - Scene-placed predicted objects remain deactivated indefinitely without calling `Destroyed()` (no state/inputs sent, though the scene asset itself remains in client builds).
- Applies to complete roots (not individual child pieces); attached objects (`PredictedParent`) and owned descendants affect ancestor visibility.
- Mirrored `NetworkIdentity` components (`>= 1.4.0`) inherit predicted ownership and visibility rather than classic `NetworkVisibilityRuleSet`.

## Cross-identity interactions & guards
- Store stable `PredictedObjectID` / `PredictedComponentID` handles (`==`/`!=` supported in `v1.5.0+`) in `STATE`, resolve at tick execution time, and mutate gameplay state strictly inside `Simulate`/`LateSimulate`.
- **`[SimulationOnly]` ILPP constraints**: only valid on **`void`** methods that are **non-abstract and non-extern** (PurrDiction's IL post-processor rejects/skips non-void, abstract, or extern targets). `[PredictionUnsafe]` flags non-rollback-safe hierarchy operations.
- **`PredictedEvent` / `PredictedEvent<T1..T16>`** (`PredictedEventMode`, `ResetDeliveryHistory()`) filters presentation one-shots — it is **neither an RPC nor networked traffic**; all peers must invoke it during simulation while gameplay mutations stay replayable in `STATE`.
- **`PredictedStateMachine` / `PredictedStateNode`**: keep movement/combat states on the rollback timeline; do not mix classic `PurrNet.StateMachine.StateMachine` into predicted simulation.
- **`PredictedPlayers`** (`onPlayerAdded`, `onPlayerRemoved`, `TryGetPlayer`, `GetPlayer`) and **`PredictedPlayerSpawner`** (`DeterministicIdentity<PlayerSpawnerState>`, `SpawnPlayer`, `SpawnAllPlayers`, `RespawnPlayer`): keep player roster spawning on the simulated timeline (`v1.5.0+` host migration keeps returning players in `PredictedPlayers` until they observe `PredictionManager`).

## Tests
Two teams, fog of war on both dynamic and scene-placed objects, `AcquireVisibility` leases, attached children (`PredictedParent` & `PredictedViewAttachment`), owner visibility overrides, late join, cross-identity collisions, and dynamic module interactions.
