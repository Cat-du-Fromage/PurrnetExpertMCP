# Network Visibility, interest management, and NetworkLOD

**Official sources**: `systems-and-modules/network-manager/network-visibility/{README.md,visibility-rules.md,whitelist-and-blacklist.md,distance-condition.md,using-the-visibility.md}` and `Runtime/Components/NetworkLOD/NetworkLOD.cs`.

## Observer Visibility (`NetworkVisibility`)
- The server decides **per player and per `NetworkIdentity`** who observes an object. When a player stops observing an identity, the object **despawns on that client** and receives zero RPCs or sync updates (calling an instance `[TargetRpc]` to a non-observer logs an error).
- Rules inside a `NetworkVisibilityRuleSet` (`DistanceRule` defaults: **`Distance = 30`**, **`Dead Zone = 5`**; `AlwaysVisibleRule`; `NoVisibilityRule`; custom `NetworkVisibilityRule`) combine with **OR** (any rule returning `true` allows visibility; an empty rule set hides non-owners). Never assume AND.
- Evaluation order (`VisilityV2.cs`): hidden parent → whitelist (`WhitelistPlayer`) → blacklist (`BlacklistPlayer`) → no rule set (visible) → owner (visible) → rule set `CanSee` (OR). See `visibility-priority.md` for full table and `OnEarlySpawn` / `Children Inherit` caveats.
- Trigger manual re-evaluation via `identity.EvaluateVisibility()`, `identity.EvaluateVisibility(player)`, or `HierarchyFactory.EvaluateVisibilityForPlayer(player)`. Note: calling `EvaluateVisibility()` on a child evaluates using `NetworkManager`'s global rule set (not an inherited parent override), and whitelist/blacklist entries on an identity bypass `Children Inherit`.

## Observer Visibility vs `NetworkLOD`

| Dimension | Observer Visibility (`NetworkVisibilityRule` / `DistanceRule`) | `NetworkLOD` (`NetworkLOD` + `NetworkLODProfile` + `ILODScheduler`) |
| --- | --- | --- |
| **Effect on remote client** | **Spawns / despawns** the object for that observer | Keeps object spawned; **throttles send rate** by distance tier |
| **Observer membership** | Adds / removes observers (`OnObserverAdded` / `OnObserverRemoved`) | **Never changes observer membership or visibility** |
| **Server API** | `EvaluateVisibility()`, `WhitelistPlayer`, `BlacklistPlayer`, `CanSee` | `GetTier(PlayerID)` (0 = full detail, always 0 for owner), `IsCulled(PlayerID)`, `ShouldSendToPlayer(PlayerID)` |
| **Built-in component support** | Enforced automatically for all `NetworkIdentity` / Sync Types / RPCs | **Caveat**: not yet consumed by built-in components (`NetworkTransform`, etc.); currently opt-in for **custom sync code** querying `ShouldSendToPlayer`/`GetTier` |
| **Best fit** | Fog of war, anti-maphack confidentiality, hard distance culling, private rooms | Custom high-entity sync loops wanting tiered update rates without despawning |

- **Do not confuse** with `ownerOnly` (filters a single `NetworkModule` to the owner) or PurrDiction `PredictedVisibility` (`PredictionManager.HideFrom`/`ShowTo`/`ResetVisibility`/`AcquireVisibility`).

## Tests
Two teams and three players at varying distances, `WhitelistPlayer`/`BlacklistPlayer` in `OnEarlySpawn`, `NetworkLOD` custom sync tiers + owner tier-0 check, ownership transfer, observer add/remove, and late join. Confirm hidden clients receive no data or RPCs.
