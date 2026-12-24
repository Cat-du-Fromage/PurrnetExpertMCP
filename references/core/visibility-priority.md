# Classic Network Visibility decision order

**Official sources**: `systems-and-modules/network-manager/network-visibility/{README.md,visibility-rules.md,using-the-visibility.md,whitelist-and-blacklist.md,distance-condition.md}`.

## Server decision for one identity and one player

The first matching condition wins (`VisilityV2.cs`):

1. A hidden Parent hides the identity.
2. The identity's `whitelist` (`WhitelistPlayer`) makes it visible to the player.
3. The `blacklist` (`BlacklistPlayer`) hides it from the player.
4. With neither a global rule set nor an override, the identity is visible.
5. The owner sees the identity.
6. A rule set combines its rules with **OR** — visible if any rule allows it (`DistanceRule` defaults: `Distance = 30`, `Dead Zone = 5`).

An empty rule set hides the identities it applies to, subject to earlier conditions. To hide an object before its first spawn packet, blacklist inside **`OnEarlySpawn()`**. Trigger reevaluation when state changes via `identity.EvaluateVisibility()`, `identity.EvaluateVisibility(player)`, or **`HierarchyFactory.EvaluateVisibilityForPlayer(player)`**.

## Multiple identities & hierarchy caveats

- Visibility applies per network component; the GameObject stays spawned while any component is observed. Calling an instance `[TargetRpc]` for a non-observer logs an error.
- Place overrides on the first relevant component in Inspector order and verify `Children Inherit`. **Important**: per-identity whitelist/blacklist **bypasses `Children Inherit`**, and calling `EvaluateVisibility()` directly on a child evaluates using `NetworkManager`'s global rules rather than a parent's override.
- Keep classic `NetworkVisibility`, `NetworkLOD` (custom-sync send-rate tiers without despawning), `ownerOnly` modules, and PurrDiction `PredictedVisibility` (`HideFrom`/`ShowTo`/`ResetVisibility`/`AcquireVisibility`) distinct.

## Cases to verify

| Case | Expected behavior |
| --- | --- |
| No rule set | Visible under default policy |
| Empty rule set + non-owner | Hidden |
| One rule allows, two deny | Visible (**OR**) |
| Hidden Parent + whitelisted child | Hidden by parent priority |
| Whitelist + blacklist both match | Whitelist wins per `VisilityV2.cs` |
| Two components with different overrides | Object stays spawned while any component is visible |
| `OnEarlySpawn` blacklist / team change | Hidden from frame 0; reevaluated cleanly via `EvaluateVisibilityForPlayer` |
