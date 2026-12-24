# Sync Types and choosing a replication mechanism

**Official sources**: `systems-and-modules/network-modules/sync-types/README.md` (`syncvar.md`, `validated-syncvar.md`, `synclist.md`, `syncdictionary.md`, `synchashset.md`, `synclazyref.md`, `syncevent.md`, `synctimer.md`, `syncinput.md`), `network-modules/syncbigdata/README.md`, `network-modules/owner-only.md`.

## Choose (exact constructors & semantics)
- **`SyncVar<T>`**: replicated durable value with `onChanged(T)` and `onChangedWithOld(T old, T new)`. Ctor: `SyncVar(T initialValue = default, float sendIntervalInSeconds = 0f, bool ownerAuth = false, bool ownerOnly = false)`.
- **`ValidatedSyncVar<T>`**: optimistic owner write with **multicast `serverValidation(T oldValue, T newValue)`** (all subscribed validators must pass), stale-ACK packet-ID guard, owner-side `onValidationFail(T failedValue, T authoritativeValue)`, `onChanged(T, bool serverValidated)` (2 args), and `onChangedWithOld(T, T, bool)` (3 args). Ctor: `ValidatedSyncVar(T initialValue = default)` (no `ownerOnly` param).
- **Collections**:
  - `SyncList<T>(bool ownerAuth = false, bool ownerOnly = false)` (plus `List<T>` overload)
  - **`SyncDictionary<TKey, TValue>(bool ownerAuth = false, bool useForceSend = false, bool ownerOnly = false)`** — **2nd-arg trap**: passing a 2nd positional `bool` sets **`useForceSend`**, NOT `ownerOnly`! Use named `ownerOnly: true`.
  - **`SyncHashSet<T>(bool ownerAuth = false, bool ownerOnly = false)`** (capital `S`)
  - `SyncArray<T>(int length = 0, bool ownerAuth = false, bool ownerOnly = false)`
  - `SyncQueue<T>(bool ownerAuth = false, bool ownerOnly = false)`
- **`SyncLazyRef<T>(bool ownerAuth = false, bool ownerOnly = false)`** (`where T : NetworkIdentity`): deferred cross-scene reference via `GlobalNetworkID`; `onChanged(T old, T new)`.
- **`SyncEvent` / `SyncEvent<T1..T5>(bool ownerAuth = false, bool ownerOnly = false)`**: one-off synchronized events (0 to 5 type params); does not replace `SyncVar` for durable state.
- **`SyncTimer(bool ownerAuth = false, float reconcileInterval = 3, bool manualUpdate = false, bool ownerOnly = false)`**: reconciled countdown (`remaining`, `Advance(float)` when `manualUpdate: true`, `onTimerStart/End/SecondTick/Paused/Resumed`).
- **`SyncInput<T>(T defaultValue = default, float hostPing = 0f)`** (`where T : unmanaged, IEquatable<T>`): owner→server input stream (`onChanged`, `onSentData`, `hostPing` delay simulation) — simpler than PurrDiction at the cost of RTT.
- **Large payloads, assets & files**: **`SyncBigData(bool ownerAuth = false, int maxKBPerSec = 15, bool ownerOnly = false)`** (`onSyncStatusChanged`), **`SyncAsset<T>`** / **`SyncTextureAsset`**, **`SyncFile<T>`** / **`SyncRawFile`** / **`SyncSpriteFile`** / **`SyncTextureFile`** (`onDataChanged`).
- **`ReliableDeltaStream<T>(IStableHashable ...)`** (`where T : unmanaged, IEquatable<T>`): reliable delta-encoded stream requiring a stable hashable key.

## `ownerOnly` and ownership
`ownerOnly: true` filters sends to the owner, not just rendering; **after ownership transfer, the previous owner retains its last local copy**. Purge or redesign before transferring sensitive data. Custom `NetworkModule` subclasses can also declare `public override bool ownerOnly => true;`.

**Module constraints**: declare as fields/properties at compile time — never `List<SyncVar<T>>`, never reassign after spawn, initialize in declaration/ctor or `OnInitializeModules()`. See `network-modules.md`.

## Tests
Late join, ownership transfer, observer changes, multicast `ValidatedSyncVar` rejection + stale ACKs, `SyncDictionary` named `ownerOnly: true`, packet loss, and large payloads.
