# Registries, scene-scoped assets, and Addressables

Official: `systems-and-modules/network-manager/network-prefabs.md`, `network-assets.md`, `scene-scoped-prefabs-and-assets.md`, `systems-and-modules/addressables/{README.md,addressable-spawning-and-despawning.md,addressable-scene-handling.md,addressable-rpcs.md}`.

- `NetworkPrefabs` (`IPrefabProvider` / `CompositePrefabProvider`) identifies spawnable prefabs across peers; registration matters even when code uses Unity `Instantiate`/`Destroy`.
- `NetworkAssets` is an **optional** cross-peer asset reference registry for dynamic `AudioClip`, `ScriptableObject`, and similar assets; regenerate registries after adding types.
- **Scene-scoped registries**: attach `NetworkScenePrefabs` and `NetworkSceneAssets` in a scene with scene-specific registries (`SceneRegistry`, identifying scene-scoped prefabs via `scopedPrefabId`). Avoid duplicating entries in global registries (global wins). Resolution order: global → active scene → other loaded scenes (the last warns because remote peers may not have that scene loaded).
- **Addressables (`v1.26.0+`)**:
  - **IL weaving & `NetworkAddressable`**: PurrNet's IL post-processor weaves Addressables RPC/asset paths and provides **`NetworkAddressable`** for networked Addressable asset references across RPCs/SyncVars.
  - `AddressableNetworkPrefabs` implements `IAddressablePrefabProvider` (custom providers can also be addressable); addressable prefabs stay out of standard `NetworkPrefabs`. Supports **`AddressableNetworkPrefabs.LoadAllAsync()`** for preloading all entries.
  - `NetworkManager.Addressables`: `LoadAddressablePrefab(guid)` (blocking) / `LoadAddressablePrefabAsync(guid)`, `SpawnAddressable[ByGuid][Async]`, `DespawnAddressable(instance)`, `RetainAddressablePrefab(guid)` / `ReleaseAddressablePrefab(guid)`, and `addressableUsage` (`AddressableUsageTracker`).
  - `NetworkRules.AddressableRules`: `syncLoadState`, `waitForLoadBeforeObserver` (prevents sending children before a client loads the addressable parent), `releaseWhenLastDespawned` (auto-releases unused addressable prefabs), and `releaseDelay`.
  - `ScenesModule.Addressables`: `LoadAddressableSceneAsync`, `UnloadAddressableSceneAsync`, `UnloadAddressableSceneByGuid`, **`TryGetSceneIdByAddressableGuid(guid, out sceneId)`**, `onAddressableSceneStartLoading`, `onAddressableSceneLoaded`.
  - Note (`v1.27.0+`): PurrNet logs a dedicated diagnostic if an instantiated prefab appears to be an Addressables copy of a normally registered prefab.
- Include an Inspector walkthrough in deliverables: `NetworkManager` slots, generated lists, `AddressableRules`, scene registries, additive load order, and build profiles.
