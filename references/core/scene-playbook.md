# Unity scenes, prefabs, and network assets — playbook

**Docs**: [Network Assets](https://purrnet.dev/docs/systems-and-modules/network-manager/network-assets), [Scene Scoped](https://purrnet.dev/docs/systems-and-modules/network-manager/scene-scoped-prefabs-and-assets), [Scene Module](https://purrnet.dev/docs/systems-and-modules/scene-module), [Addressables](https://purrnet.dev/docs/systems-and-modules/addressables), [Connection/Player Events](https://purrnet.dev/docs/systems-and-modules/network-manager/connection-and-player-events).

## 1. Diagnostic table

| Symptom | Inspect |
| --- | --- |
| Client connected but does not see prefab | `NetworkIdentity`, prefab registry, `NetworkRules`, visibility (`OnEarlySpawn` blacklists), `onPlayerLoadedScene` |
| New player sees an empty world | `onPlayerLoadedScene`, observers, durable Sync Types/snapshots, loaded scene state |
| Instantiation works in Editor but fails in build | Prefab included in registry, Addressables catalog, Build Settings scenes, registry resolution |
| Same prefab spawns twice | Host `asServer` branch, spawn path, `StartFlags` auto-start, idempotent init |
| Memory degrades across scenes | Oversized global registry, missing `NetworkScenePrefabs`/`NetworkSceneAssets`, Addressables release (`AddressableRules.releaseWhenLastDespawned`), pooling |

## 2. Inspector checklist

1. Boot scene: `NetworkManager`, transport, `NetworkRules`, `NetworkPrefabs` / `AddressableNetworkPrefabs` / `NetworkAssets`.
2. Non-global gameplay scene: create scene-scoped `SceneRegistry` ScriptableObjects bound to that scene; attach `NetworkScenePrefabs` and `NetworkSceneAssets` in the scene.
3. Avoid duplicates with the global registry (global wins). Instantiate objects in **the scene that owns the registry**; falling back to another loaded scene risks missing assets on peers.
4. Load/unload networked scenes via `NetworkManager.sceneModule` (`PurrSceneSettings`, `UnloadSceneOptions`) and wait for `onPlayerLoadedScene` / `onPlayerUnloadedScene` and observer callbacks.
5. Addressables: register in `AddressableNetworkPrefabs` (preload via `LoadAllAsync()` if desired), configure `NetworkRules.AddressableRules` (`syncLoadState`, `waitForLoadBeforeObserver`, `releaseWhenLastDespawned`, `releaseDelay`), use `TryGetSceneIdByAddressableGuid` for addressable scenes, and test slow loads/cancellation/release.

## 3. Timing and callbacks

- Transport `Connected` happens before authentication and `PlayerID` assignment; `networkManager` is `null` in `NetworkBehaviour.Awake()`.
- `onPlayerJoined` runs **after** authentication (and fires for bots too — filter `player.isBot`), before all scenes finish loading.
- `OnEarlySpawn()` runs before observer evaluation (ideal for initial visibility/whitelist/blacklist setup); `autoSpawnOnInstantiate = false` + `NetworkManager.main.Spawn(...)` handles custom pre-spawn init.
- Callbacks with `bool asServer` run twice on a listen host — guard server-only work with `if (!asServer) return;` or use parameterless `OnSpawned()`.
- `OnObserverAdded` / `OnObserverRemoved` run server-side for targeted per-observer payloads, not as a replacement for global durable state.

## 4. Mandatory tests

Host + clone / 2 remote client builds, late join, cookie reconnect, additive scenes (`PurrSceneSettings`/`UnloadSceneOptions`), scene unload under observation, mid-load disconnect, scene-only prefab, pool reuse (`HierarchyPool.Warmup` / `UnityProxy.InstantiateDirectlyFromPool`), and dynamic asset serialization (`AudioClip` / `NetworkAddressable`).
