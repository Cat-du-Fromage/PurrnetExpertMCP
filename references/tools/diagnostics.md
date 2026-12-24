# PurrNet Diagnostics Workflow and Utilities

Official docs: `systems-and-modules/bandwidth-profiler.md`, `tools/type-hash-resolver.md`, `systems-and-modules/transports/simulating-latency.md`, `tools/conversion-tool/README.md`, `systems-and-modules/instance-handler.md`, `systems-and-modules/bots.md`.

1. **Collect evidence**: resolved package versions/hashes (`dev.purrnet.purrnet` and `dev.purrnet.purrdiction` separately), Unity `Editor.log`/`Player.log`, failing role (host/client/dedicated), scene, transport, connection state, tick, and minimal reproduction.
2. **StatisticsManager (Server FPS & live network stats)**: add the `StatisticsManager` component (on-screen display + server FPS stats) to verify whether the server/host is holding target tick FPS before chasing interpolation or transport jitter.
3. **Bandwidth Profiler**: `Tools -> PurrNet -> Analysis -> Bandwidth Profiler`. Inspect per-object traffic, RPC payloads, parameters, and dropped fragmented unreliable messages (`Expired`, `Evicted`, `BudgetExceeded`, `SequencedStale`). Save traces to file and load them in the Editor to analyze headless/dedicated server runs. Compare before/after byte counts rather than guessing.
4. **Debug Feature Toggles (`Tools -> PurrNet -> Features -> Debug`)**:
   - `Enable Delta Validator` (`PURR_DELTA_CHECK`): diagnose corrupted delta-packed state, mismatched custom delta packers, or multi-scene prediction sync divergence.
   - `Enable Leak Detection` (`PURR_LEAKS_CHECK`): leak checker for `DisposableList`, `DisposableDictionary`, `DisposableArray`, and `DisposableHashSet` (essential for GC spikes and PurrDiction state/input leaks).
   - `Enable Pool Debug` (`PURRNET_DEBUG_POOLING`) and `Enable MTU Debugging`: trace pooling lifecycle and MTU fragmentation issues.
5. **PurrDiction Profiler**: `Tools -> PurrDiction -> Analysis -> Profiler` (`PurrdictionProfiler`) for rollback/re-simulation and prediction tick profiling.
6. **Type Hash Resolver**: `Tools -> PurrNet -> Analysis -> Type Hash Resolver`. Accepts signed/unsigned decimal or `0x` hashes and reports the matching type, assembly, and registration status; it does **not** register the type.
7. **Version Mismatch Enforcement & Editor Clones Toolbar**: client/server PurrNet version parity is enforced via `MiscRules.versionMismatchBehaviour` (`VersionMismatchBehaviour.Warning` / `Deny`) inside `AuthModule` / `AuthenticationBehaviour` (there is no standalone version validator window). Use the Editor/clones toolbar debug display when testing locally; note Unity Multiplayer Play Mode (MPPM) roles do not drive PurrNet — `NetworkManager` Start Flags do.
8. **Simulated latency**: test packet loss, jitter, RTT, and mismatched client/server frame rates on both host and remote builds; record exact provider and settings. Note Network Simulation requires the `SIMULATE_NETWORK` define and is compiled out of release builds even if `includeInBuild = true` (and latency is per-direction, so 100 ms ≈ 200 ms RTT).
9. **InstanceHandler**: use documented registry/manager lookup patterns instead of inventing ad-hoc global singletons.
10. **Bots**: useful for repeatable load/logic tests; verify bots follow the intended network lifecycle and do not assume parity with real remote clients without testing.
11. **Conversion Tool**: when migrating from Mirror or FishNet, inspect the official converter recipes and perform manual review rather than assuming 1:1 semantic equivalence.

Build a minimal reproduction on known package versions before rewriting core networking systems.
