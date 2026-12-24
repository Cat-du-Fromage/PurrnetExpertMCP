# Choosing a synchronization mechanism & Sync Types decision matrix

Official: `systems-and-modules/remote-procedure-call-rpc/`, `broadcast.md`, `network-modules/sync-types/`, `syncbigdata/`, `owner-only.md`, `client-side-prediction/`.

## 1. Master decision table: RPCs vs Broadcasts vs Sync Types vs Modules vs PurrDiction

| Mechanism | When to use | Channel / Reliability | MTU / Payload | Late-join behavior | Anti-patterns |
| --- | --- | --- | --- | --- | --- |
| **RPCs** (`[ServerRpc]`, `[ObserversRpc]`, `[TargetRpc]`, Awaitable, Static, Generic, `[LocalMode]`) | One-off actions, client intents → server, targeted notifications, request/response (`Task`/`UniTask`) on a `NetworkIdentity` (or static) | Configurable `channel` (`ReliableOrdered`, `ReliableUnordered`, `UnreliableSequenced`, `Unreliable`), `immediate`, `deltaPacked` | Governed by `mtuExceeded` / `NetworkManager.mtuExceededBehaviour` (`UpgradeToReliable`, `Drop`, `Fragment`); avoid large files | Ephemeral unless `bufferLast: true` (replays **only the single latest call**) | Rebuilding durable world state from buffered RPCs; trusting client damage; firing RPCs inside PurrDiction `Simulate` |
| **Broadcasts** (`SendToServer`, `SendToAll`, `Send`, `SendToScene`, `Subscribe`) | Stateless/global messages with **no `NetworkIdentity`** (auth handshake, lobby notices, server-wide alerts) | Explicit `Channel` parameter (default `ReliableOrdered`) | Same transport MTU limits; keep payloads compact | None (ephemeral; not buffered for late joiners) | Using broadcasts for per-entity durable state; trusting pre-auth connection broadcasts; forgetting `Unsubscribe` |
| **Sync Types** (`SyncVar`, `ValidatedSyncVar`, collections, `SyncEvent`, `SyncTimer`, `SyncInput`, `SyncBigData`/`Asset`/`File`, `ReliableDeltaStream`) | Durable replicated state, collections, countdowns, rate-limited large files/textures, or simple non-predicted input | Reliable delta/state sync (except `SyncInput` high-frequency stream); `SyncVar` supports `sendIntervalInSeconds` | Small-to-medium per-field deltas; **`SyncBigData`/`SyncFile`/`SyncAsset`** chunk large transfers (`maxKBPerSec`) | **Automatic initial snapshot** on spawn/observer add (except `SyncEvent`, which is ephemeral) | Putting `SyncVar` in `List<SyncVar<T>>`; reassigning after spawn; assuming `ownerOnly` wipes previous owner's local copy |
| **Custom `NetworkModule`** | Reusable composable netcode bundling RPCs, Sync Types, and lifecycle hooks (`OnSpawned`, `OnOwnerChanged`) across identities | Uses inner RPCs/Sync Types or custom tick/delta sends | Depends on inner fields/packers | Follows inner Sync Types / custom observer serialization | Circular nesting (`A→B→A`); dynamic runtime module creation (classic modules are static fields/properties) |
| **PurrDiction** (`INPUT`, `STATE`, `PredictedEvent`, `PredictedHierarchy`, `PredictedModule`) | Lag-free responsive movement, rollback physics, competitive projectiles/combat requiring client-side prediction | Dedicated prediction frame/input pipeline (reliable frames + repeated inputs) | Keep `INPUT`/`STATE` compact; use `Disposable*` + `IDuplicate<T>` | Full verified frame automatically reconstructs predicted world & hierarchy | Mixing `SyncVar`/classic RPCs/`Instantiate` into `Simulate`; reading live `Input`/`Time.deltaTime`; skipping `STATE` mutations on catch-up |

## 2. Sync Types detailed selector

| Need | Candidate | Mandatory caveat |
| --- | --- | --- |
| Persistent value (HP, score, phase) | `SyncVar<T>` | Server or `ownerAuth`; `onChanged` & `onChangedWithOld` unsubscription |
| Optimistic owner write + server approval | `ValidatedSyncVar<T>` | Enforce game rules in `serverValidation`; handle `onValidationFail`; no `ownerOnly` ctor |
| Ordered list / fixed array / FIFO queue | `SyncList<T>` / `SyncArray<T>` / `SyncQueue<T>` | Serializable elements; use `NetworkID` / `SyncLazyRef` for cross-scene refs |
| Map / unique set | `SyncDictionary<K,V>` / `SyncHashSet<T>` | Key equality & mutation events (note `SyncHashSet` capital `S`) |
| One-off module event | `SyncEvent` / `SyncEvent<T>` | Ephemeral; late joiners do not replay past events |
| Reconciled countdown | `SyncTimer` | `reconcileInterval` tradeoff (`onTimerStart/End/SecondTick/Paused/Resumed`) |
| Cross-scene deferred reference | `SyncLazyRef<T>` | Resolves via `GlobalNetworkID`; reverts to `null` on despawn/unload |
| Input→server without client prediction | `SyncInput<T>` | Requires `where T : unmanaged, IEquatable<T>`; incurs RTT vs PurrDiction |
| Large async bytes / files / textures / assets | `SyncBigData`, `SyncFile<T>` (`SyncRawFile`, `SyncSpriteFile`, `SyncTextureFile`), `SyncAsset<T>` (`SyncTextureAsset`) | Rate-limited (`maxKBPerSec`), async readiness (`onSyncStatusChanged`/`onDataChanged`), enforce size caps |
| Reliable delta-encoded stream | `ReliableDeltaStream<T>` | Requires `where T : unmanaged, IEquatable<T>` |
| Owner-private module | `ownerOnly: true` | Previous owner retains stale local copy on ownership transfer — purge first if sensitive |

Verify exact constructor overloads and signatures in the installed package before coding; test late join, ownership transfer, observer visibility, packet loss, and malicious clients.
