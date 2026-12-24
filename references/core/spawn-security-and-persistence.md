# Client spawning, server validation, and DontDestroyOnLoad persistence

**Official sources**: `systems-and-modules/network-identity/spawning-and-despawning/client-spawning-validation.md`, `systems-and-modules/network-identity/dont-destroy-on-load.md`, `systems-and-modules/network-manager/network-rules.md`.

## When to use client spawn validation

- When `NetworkRules` permit client spawning (`SpawnRules.spawnAuth`), **register a server `onClientSpawnValidate` validator** enforcing prefab allowlists, quotas, and permissions. Observation is not authorization.
- When only the server spawns objects, validate intent in server RPCs/INPUT instead of adding an unused client spawn validator.
- A `SpawnPacket` can represent a **partial** hierarchy creation: `packet.TryGetRawPrefab(manager, out var prefab)` succeeds for simple prefab spawns. Explicitly reject or handle partial packets rather than assuming every packet maps to a single prefab.
- **`NetworkRules` built-in presets**: `ServerStrict` (authoritative server), `ServerOwner` (balanced server/owner), `Unsafe` (untrusted prototyping only), `Unsafe-HostMigration` (host migration preset), and `Unsafe-Persistent` (persistent objects/scenes preset). Verify active preset and `SpawnRules` (`autoSpawnOnInstantiate`, `autoSpawnOnInstantiateAsync`, `cleanupSpawnedObjects`, `despawnIfOwnerDisconnects`).

## Minimal validator sketch (adapted from docs, not compiled in Unity, not production-ready)

```csharp
using PurrNet;
using PurrNet.Modules;
using UnityEngine;

public sealed class BasicSpawnGate : MonoBehaviour
{
    [SerializeField] private NetworkManager manager;

    private void OnEnable()
    {
        if (manager != null)
            manager.onClientSpawnValidate += Validate;
    }

    private void OnDisable()
    {
        if (manager != null)
            manager.onClientSpawnValidate -= Validate;
    }

    private bool Validate(PlayerID player, SpawnPacket packet)
    {
        if (!packet.TryGetRawPrefab(manager, out var prefab))
            return false;

        // Enforce allowlist, per-player quota, permissions, scene, and gameplay rules before returning true.
        return false;
    }
}
```

This sketch denies all spawns until you implement your allowlist/quota rules.

## `DontDestroyOnLoad` (DDOL) and "Not Spawned"

- Move a persistent `NetworkIdentity` into the DDOL scene **before the network starts** (e.g., in `Awake`).
- If `NetworkManager` itself is not in the DDOL scene, enable **`alwaysIncludeDontDestroyOnLoadScene`** in `NetworkRules` → Scene Rules (`NetworkSceneRules.alwaysIncludeDontDestroyOnLoadScene`, queried via `NetworkRules.ShouldAlwaysIncludeDontDestroyOnLoadScene()`). Otherwise DDOL identities remain **Not Spawned**.
- Test additive scene unloads, scene transitions, and reconnects to ensure no duplicate `NetworkManager` or duplicate persistent identities.

## Observable verification

1. Authorized client: allowlisted prefab within quota spawns on both clients.
2. Unauthorized client: server rejects packet, client speculative object is removed, no state leaks.
3. Partial `SpawnPacket`: handled or rejected cleanly without exceptions.
4. Scene transition: DDOL identity stays spawned with no duplicates; verify reverse case when `alwaysIncludeDontDestroyOnLoadScene` is off.
5. Reconnect and late join: durable state and observers stay consistent.
