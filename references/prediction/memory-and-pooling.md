# Memory, history, disposable collections, and predicted pooling

**Sources**: `client-side-prediction/disposable-collections.md`, `best-practices.md`, `predicted-hierarchy.md`, `predicted-modules/README.md`.

- States and history buffers are duplicated and pruned every tick. For dynamic collections inside `STATE`, use `PurrNet.Pooling` disposable types: **`DisposableList<T>`**, **`DisposableDictionary<K,V>`**, **`DisposableHashSet<T>`**, and **`DisposableArray<T>`** — create via `.Create(...)` and dispose inside `STATE.Dispose()`.
- Never share a disposable buffer across shallow struct copies (`var b = a;` followed by two `Dispose()` calls). Call `.Duplicate()` and implement **`IDuplicate<T>`** on composite state structs containing disposable collections. Implement `IEquatable<T>` when state equality/delta comparison is non-trivial.
- **Prefab pooling (`v1.5.0+`)**: `PredictedPrefab.pooling` (`PoolSettings`) is **`[Obsolete]`** — configure **`PredictedPrefab.pooled`** and **`PredictedPrefab.warmupCount`** instead. Handle per-identity pool recycling cleanly via **`OnAddedToPool()`** and **`OnRemovedFromPool()`** (and `ReleaseStateForPool()` on custom `PredictedModule`s).
- Store stable **`PredictedObjectID`** / **`PredictedComponentID`** handles (`==`/`!=` in `v1.5.0+`) instead of raw `GameObject`/`Component` references, which invalidate across rollback, deletion, and pool reuse.
- Physics contact lists (`PhysicsCollision` / contact buffers) are valid only inside the physics callback; never retain them across ticks. Clear external listeners when a dynamic `PredictedModule` disposes (`onDisposed`).
- `PURR_LEAKS_CHECK` in the Editor tracks leaked disposable allocations; verify the define in your installed package before relying on it.

## Tests
1000 repeated spawns/despawns, rollback every few ticks, long replays, `OnAddedToPool`/`OnRemovedFromPool` state reset, double-dispose checks, expired contact references, and heap allocation profiling.
