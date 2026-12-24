# PurrDiction mirror identities and versioned visibility

**Official sources**: `client-side-prediction/built-in-components/predicted-identity-spawner.md`, `client-side-prediction/predicted-visibility.md`, `client-side-prediction/predicted-hierarchy.md`, `client-side-prediction/security.md`.

## Version gate

| PurrDiction version | Documented behavior |
| --- | --- |
| **`>= 1.4.0`** | A `NetworkIdentity` inside a predicted prefab mirrors automatically via `PredictedNetworkMirror`. Remove the `[Obsolete]` `PredictedIdentitySpawner`. |
| **`< 1.4.0`** | A predicted prefab needing a `NetworkIdentity` may require the legacy `PredictedIdentitySpawner` bridge. Verify exact installed version and docs. |
| Unknown / conflicting versions | Inspect installed package source before authoring mirror code. |

Starting in `1.4.0`, the predicted world drives the mirror lifecycle:
- Clients create the mirrored `NetworkIdentity` after the server verifies topology; IDs, owners, and observers come from the predicted world.
- The mirror follows `PredictedHierarchy` and its pooling (`pooled`/`warmupCount`). Leave classic spawn/despawn to the predicted lifecycle; buffered RPCs wait for observer readiness.
- Classic spawn and visibility `NetworkRules` do not govern mirrored identities; control visibility on the predicted root.
- Use RPCs and Sync Types on the mirror only for non-replayed data (display names, chat, UI). Keep predicted simulation as the single gameplay writer.
- Avoid placing mirrored `NetworkIdentity` on high-count projectiles or debris due to per-identity overhead.

## Predicted visibility (dynamic AND scene-placed objects)

- Server API on `PredictionManager`: **`HideFrom(PlayerID, PredictedObjectID)`**, **`ShowTo(PlayerID, PredictedObjectID)`**, **`ResetVisibility(PlayerID, PredictedObjectID)`**, and scoped **`AcquireVisibility(PlayerID, PredictedObjectID)`** (returns `IDisposable` visibility lease).
- **Both `hierarchy.Create` and scene-placed predicted objects ARE tracked and hidden** by this API, with one lifecycle difference:
  - **`hierarchy.Create` objects**: deactivated on hide, wait a ~2s grace period, then destroy/pool on the client; showing again acts like a fresh network spawn.
  - **Scene-placed predicted objects**: deactivated indefinitely on hide without invoking `Destroyed()` (and no state/input updates sent). **Security caveat**: scene-placed assets still exist in shipped client builds — never hide secret scene geometry purely via visibility.
- An owned descendant forces visibility of itself and required ancestors; `PredictedParent` reparenting updates ancestor/descendant visibility accordingly.

## Example: predicted avatar with display name

1. Use `PredictedIdentity<INPUT, STATE>` + `PredictedTransform` for movement, stamina, and collisions.
2. Place a mirrored `NetworkIdentity` (`>= 1.4.0`) for display name/chat with a SyncVar outside `Simulate`.
3. To hide the avatar from an opposing team, call `predictionManager.HideFrom(player, rootObjectId)` on the server (or `ShowTo` / `ResetVisibility` / `AcquireVisibility` when revealed).
4. Test rejected speculative spawns, rollbacks, ownership transfers, team visibility changes, scene-placed hidden objects, late join, pool reuse, and deletion.

**Status**: documented workflow (not compiled in Unity); confirm exact APIs in the installed PurrDiction package.
