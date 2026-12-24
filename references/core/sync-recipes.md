# Sync Types Recipes: Choose, Implement, Validate

**Sources**: [SyncVar](https://purrnet.dev/docs/systems-and-modules/network-modules/sync-types/syncvar), [ValidatedSyncVar](https://purrnet.dev/docs/systems-and-modules/network-modules/sync-types/validated-syncvar), [Owner Only](https://purrnet.dev/docs/systems-and-modules/network-modules/owner-only), [SyncInput](https://purrnet.dev/docs/systems-and-modules/network-modules/sync-types/syncinput), [SyncEvent](https://purrnet.dev/docs/systems-and-modules/network-modules/sync-types/syncevent), [Common Pitfalls](https://purrnet.dev/docs/systems-and-modules/network-modules/common-pitfalls). See also `core/sync-types.md` and `core/serialization-advanced.md`. Examples are not compiled in Unity; verify signatures in the installed package.

## 1. Choose the replication type

| Kind of data | First choice | Validation / constraint |
| --- | --- | --- |
| Health, score, persistent state | `SyncVar<T>` | Authority updates; initial snapshot for late join (`onChanged` / `onChangedWithOld`) |
| Inventory / collection | `SyncList<T>`, `SyncDictionary<K,V>`, `SyncHashSet<T>`, `SyncArray<T>`, `SyncQueue<T>` | Serializable elements; never `List<SyncVar<T>>`; pass named `ownerOnly: true` on `SyncDictionary` (2nd arg is `useForceSend`!) |
| Optimistic owner write + server approval | `ValidatedSyncVar<T>` | Multicast `serverValidation`, stale-ACK guard, `onValidationFail`, `onChanged(T, bool)` |
| One-off event without persistent state | `SyncEvent` / `SyncEvent<T1..T5>` | Does not replay full history to late joiners |
| Continuous input to server logic | `SyncInput<T>(default, hostPing)` (`unmanaged, IEquatable<T>`) | Accepts RTT latency (`onSentData`, `hostPing`); compare with PurrDiction |
| Countdown | `SyncTimer` | `reconcileInterval`, `manualUpdate` + `Advance(float)`, `remaining` |
| Large async bytes, files, or textures | `SyncBigData` (`maxKBPerSec = 15`), `SyncFile<T>` (`SyncRawFile`, `SyncSpriteFile`, `SyncTextureFile`), `SyncAsset<T>` (`SyncTextureAsset`) | Rate-limited, async readiness (`onSyncStatusChanged` / `onDataChanged`), size caps |
| Reliable delta-encoded stream | `ReliableDeltaStream<T>(IStableHashable)` | Requires `where T : unmanaged, IEquatable<T>` |
| Owner-private state | `ownerOnly: true` (or `public override bool ownerOnly => true;`) | Previous owner retains already-disclosed value on transfer |
| Predicted rollback input/state | PurrDiction `INPUT` / `STATE` | Never use `SyncVar` inside predicted `Simulate` |

## 2. Synchronized Health: minimal documented sketch (not compiled in Unity)

```csharp
using PurrNet;
using UnityEngine;

public class ExampleHealth : NetworkBehaviour
{
    private SyncVar<int> _health = new(100);

    protected override void OnSpawned()
    {
        _health.onChanged += HealthChanged;
        if (isServer) _health.value = 100;
    }

    protected override void OnDespawned()
    {
        _health.onChanged -= HealthChanged;
    }

    private void HealthChanged(int newHealth) => Debug.Log($"Health updated: {newHealth}");
}
```

Use parameterless `OnSpawned()` / `OnDespawned()` (or guard `asServer`) so listen hosts do not double-subscribe. Do not blindly reset health to `100` if a **pooled** or reconnected object must preserve prior state — choose an explicit reset policy.

## 3. `ownerOnly`: example and privacy pitfall

```csharp
private SyncList<int> _inventory = new(ownerOnly: true);
private SyncDictionary<int, int> _wallet = new(ownerOnly: true); // named arg avoids useForceSend trap!
private SyncVar<int> _gold = new(0, ownerOnly: true);
```

Non-owners never receive updates even while observing the object. **On ownership transfer**, the previous owner retains its local copy of the last state — purge sensitive data first or give each player a dedicated private identity.

## 4. `ValidatedSyncVar`: workflow to test

- Owner writes optimistically (`onChanged(newValue, serverValidated: false)`); server runs all subscribed `serverValidation(oldValue, newValue)` handlers (multicast) and confirms or rejects (`onValidationFail(failedValue, authoritativeValue)` on owner; stale ACKs are ignored via internal packet IDs).
- Enforce full business rules (currency, stock, cooldown, ownership) in server state, not just numeric ranges.
- Test missing owner, ownership transfer, rapid edits/stale ACKs, latency, and malicious clients.

## 5. Validity checklist

1. Declare modules as fields/properties of `NetworkIdentity`/`NetworkBehaviour`; initialize before spawn (`OnInitializeModules()`). Never reassign after spawn.
2. Distinguish `ownerAuth` (write rights) from `ownerOnly` (recipients) and `NetworkRules`/`NetworkVisibility`.
3. Test serializer, observers, permissions, host, dedicated server, 2 remote clients, late join, and reconnect.
