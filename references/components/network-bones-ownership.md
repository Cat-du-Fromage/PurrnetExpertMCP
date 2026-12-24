# NetworkBones, NetworkOwnershipToggle, NetworkServerToggle, and NetworkLOD

**Official sources**:
- [Network Bones](https://purrnet.dev/docs/plug-n-play-components/network-bones)
- [Network Ownership Toggle](https://purrnet.dev/docs/plug-n-play-components/network-ownership-toggle)
- [Network Animator](https://purrnet.dev/docs/plug-n-play-components/network-animator)

These components are **not** interchangeable with `NetworkTransform` / `NetworkAnimator` or PurrDiction `PredictedTransform`. Inspect their Inspector fields in the installed version before writing code.

## NetworkBones
Synchronizes bone hierarchies (ragdolls, IK limbs, articulated visuals; `_ownerAuth = true` by default). Inspector fields use `[PurrLock]` (locked while networked), include **Extra Bones** for non-avatar/custom transforms, and use built-in position/rotation quantization defaults to save bandwidth. Ensure only one writer controls observer poses; for standard characters, prefer syncing animation parameters over dozens of bones.

## NetworkOwnershipToggle & NetworkOwnershipDebug
`NetworkOwnershipToggle` enables/disables GameObjects and components based on ownership (`Setup(bool asOwner)`). Pair with **`NetworkOwnershipDebug`** during development to inspect runtime ownership state. Always separate **local presentation/input** (camera, HUD, input) from **server-authoritative validation** (inventory, damage) — disabling a component on a non-owner is never security. Test unowned spawn, local/remote owner, transfer, host, and dedicated server. Also note **`PrefabLink`** for linking prefab sub-identities where needed.

## NetworkServerToggle
Built-in `NetworkIdentity` component (`PurrNet/Network Server Toggle`, `Setup(bool asServer)`) that toggles `_toActivate`/`_toDeactivate` GameObjects and `_toEnable`/`_toDisable` `Behaviour`s on `OnSpawned()` based on `isServer`. Verify listen-host mode (`isServer == true`).

## NetworkLOD
Opt-in server-side distance LOD (`NetworkLOD` + `NetworkLODProfile` + optional `ILODScheduler`) resolving per-observer detail tiers (`GetTier(PlayerID)`, `IsCulled(PlayerID)`, `ShouldSendToPlayer(PlayerID)`). **Never changes observer membership or visibility** — and **caveat**: not yet consumed by built-in components (`NetworkTransform`, etc.); currently opt-in for custom sync code. Owners always resolve to tier 0.
