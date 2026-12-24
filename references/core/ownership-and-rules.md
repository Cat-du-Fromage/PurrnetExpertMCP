# Authority, ownership, and NetworkRules

**Official sources**: `systems-and-modules/network-manager/network-rules.md`, `systems-and-modules/network-identity/ownership.md`, `network-identity/spawning-and-despawning/client-spawning-validation.md`, `terminology/server-auth-safe.md`, `terminology/client-auth-everyone-unsafe.md`.

- Define initiator, authorized actor, validation logic, authoritative state, and receivers for every feature. Owning an object does not grant unrestricted rights over child identities or server state.
- **`NetworkRules` presets** (`Assets/PurrNet/Defaults/NetworkRules/`): **`ServerStrict`** (authoritative server default for competitive games), **`ServerOwner`** (balanced server + owner), **`Unsafe`** (prototyping only — zero anti-cheat), **`Unsafe-HostMigration`**, and **`Unsafe-Persistent`**.
- **Runtime mutation warning**: `NetworkRules` is a shared `ScriptableObject` asset. Before calling runtime mutators like `SetSceneCleanupModeOnDisconnect(mode)`, clone it: `var copy = Instantiate(rules); copy.SetSceneCleanupModeOnDisconnect(mode); networkManager.SetNetworkRules(copy);`.
- Key rule groups: `SpawnRules` (`spawnAuth`, `despawnAuth`, `defaultOwner`, `propagateOwnershipByDefault`, `despawnIfOwnerDisconnects`, `cleanupSpawnedObjects`, `includeInstantiatedSceneObjects`, `autoSpawnOnInstantiate`, `autoSpawnOnInstantiateAsync`), `OwnershipRules`, `RpcRules` (`ignoreRequireServerAttribute`, `ignoreRequireOwnerAttribute`, `targetRpcsCanTargetServer`), `NetworkSceneRules` (`removePlayerFromSceneOnDisconnect`, `sceneCleanupModeOnDisconnect`, `alwaysIncludeDontDestroyOnLoadScene` → `ShouldAlwaysIncludeDontDestroyOnLoadScene()`), `HostMigrationRules` (`migrateAsHost`, `sharePlayerCookiesWithPeers`), `AddressableRules`, `VisibilityRules`, `NetworkTransformRules`, `NetworkIdentityRules`, `MiscRules`.
- **Authority & host sender traps**:
  - `[ServerRpc(requireOwnership: false)]` widens callers; always validate `RPCInfo.sender` and gameplay rules server-side (camelCase params: `requireOwnership`, `runLocally`, `requireServer`).
  - **Listen-host trap**: when a listen host calls a `[ServerRpc]` from its own local client, **`info.sender.isServer` is `false`** (it represents the host's client `PlayerID`) — check **`info.asServer`** (or `isServer`) instead of `info.sender.isServer`.
  - **`isController` vs `IsController(...)`**: `identity.isController` checks ownership (`isOwner` when owned, else server); `IsController(bool ownerAuth)` and `IsController(PlayerID?, bool ownerAuth, bool asServer)` evaluate explicit `ownerAuth` flags used by components like `NetworkTransform`/`NetworkAnimator`.
  - Runtime context guards: `[Server]`, `[Owner]`, `[Client]`, and `[GuardFailureAction]`.
- When client spawning is allowed, attach a server `onClientSpawnValidate` validator to reject unauthorized prefabs/positions/quotas; never trust client-supplied `NetworkIdentity` values.
- Ownership changes: handle initialization, observers, `ownerOnly` data (old owner keeps its last local copy — purge before transfer if sensitive), and server cleanup.
- PurrDiction `PredictionPolicy` controls **client simulation timelines**, not `NetworkRules` authorization.

## Hostile review
Test non-owner RPC calls, host vs client `RPCInfo.asServer`, forged parameters, negative currency/quantities, disallowed prefab spawns, and message spam on both host and dedicated server.
