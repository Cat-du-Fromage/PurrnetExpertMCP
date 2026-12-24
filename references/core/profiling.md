# Performance, bandwidth, and profiling

**Official sources**: `systems-and-modules/bandwidth-profiler.md`, `readme/performance/`, `systems-and-modules/bitpacker-serialization/`, `plug-n-play-components/network-transform.md`, `network-transform/adaptive-sync.md`, `client-side-prediction/disposable-collections.md`.

- Measure before optimizing: bytes/s by category and object, RPC counts, tick time, correction rate, history length, GC allocations, and server vs client CPU.
- **Built-in profiling & analysis tools**:
  - **Tools → PurrNet → Analysis → Bandwidth Profiler** (`ProfilerWindow`, plus `BandwidthProfilerToFile` for headless/dedicated capture; note `v1.26.0+` keeps newest samples when trimming).
  - **Tools → PurrNet → Analysis → DeltaPacker Analysis** (`DeltaPackerAnalysisWindow`) to inspect delta compression payloads and savings.
  - **`StatisticsManager`** (runtime ping, jitter, packet loss, and server FPS) to distinguish server CPU stalls from network jitter.
  - **`NetworkLOD`** (`NetworkLODProfile`, `ILODScheduler`) and `NetworkTransform` **`AdaptiveSyncLevel`** (`Conservative` / `Balanced` / `Aggressive` / `VeryAggressive`) to trim high-entity fan-out without breaking observer visibility.
- Reduce high-frequency traffic: pick the right Sync Type/`SyncInput`, tune send intervals/delta packing, use unreliable channels only where loss is safe, and keep payloads under MTU.
- Use `NetworkVisibility` and `ownerOnly` to **avoid sending** unneeded data (while remembering old-owner retention on ownership transfer).
- In PurrDiction, snapshots duplicate frequently during rollback: use `DisposableList`/`DisposableDictionary`/`DisposableHashSet`/`DisposableArray`, `IDuplicate<T>`, `Dispose()`, and the least expensive `PredictionPolicy` that preserves correctness.
- Never trust dated benchmarks; measure under your project's actual build and platform profile.

## Test matrix
2/4/8+ clients (matching target scale), 60/120 ms RTT, 0/1/5% packet loss, jitter, 30/60 tick rate, 30/144 FPS, headless dedicated server, entity spikes, and late joins. Report only measured numbers.
