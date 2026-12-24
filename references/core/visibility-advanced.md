# Network Visibility: exact evaluation order and pitfalls

Official: `systems-and-modules/network-manager/network-visibility/{README.md,visibility-rules.md,whitelist-and-blacklist.md,distance-condition.md,using-the-visibility.md}`.

## Server evaluation order

For a player and a `NetworkIdentity`, the first matching condition wins (`VisilityV2.cs`):
1. Parent hidden → child hidden.
2. Player in the identity's **whitelist** (`WhitelistPlayer`) → visible.
3. Player in the identity's **blacklist** (`BlacklistPlayer`) → hidden.
4. No applicable rule-set → visible.
5. Player is owner → visible.
6. **At least one rule in rule-set returns `true`** → visible; otherwise hidden.

Multiple rules combine with **OR**, not AND. `DistanceRule` defaults to **`Distance = 30`**, **`Dead Zone = 5`**. To prevent an object from flashing to clients on its initial spawn frame, apply `BlacklistPlayer` / `WhitelistPlayer` inside **`OnEarlySpawn()`** (before observers are evaluated).

## Component, hierarchy, and re-evaluation caveats

- Observers are tracked per network component, not only per GameObject; a GameObject remains spawned while at least one component is visible, and `OnObserverAdded`/`OnObserverRemoved` fire per component. Calling an instance `[TargetRpc]` to a non-observer logs an error.
- Per-identity rule-set override propagates downwards with **Children Inherit**, so place overrides on the top relevant component. **Caveats**: (1) an identity's **whitelist/blacklist bypasses `Children Inherit`**, and (2) calling **`child.EvaluateVisibility()` directly evaluates against `NetworkManager`'s global rule set** rather than a parent's override (evaluate from the parent or use `HierarchyFactory.EvaluateVisibilityForPlayer(player)`).
- Visibility is **not continuously recalculated** for non-polling rules; trigger re-evaluation when game state changes (`EvaluateVisibility`, `HierarchyFactory.EvaluateVisibilityForPlayer`). `CanSee` runs server-only; give cheaper rules lower `complexity`.
- Visibility controls replication, not server authorization — still validate actions server-side. `NetworkLOD` is separate (send-rate tiers without changing observers; custom sync code only). PurrDiction predicted visibility uses `PredictionManager.HideFrom`/`ShowTo`/`ResetVisibility`/`AcquireVisibility`.

Tests: 3 players, mixed owners, `OnEarlySpawn` blacklists/whitelists, nested children with parent override, per-component overrides, scene loads, late join, and re-evaluation after team change.
