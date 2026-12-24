# Debugging by Symptom — Diagnostic Pathways

**For any PurrNet bug symptom**: also open `references/historical/triage-playbook.md` and run `scripts/historical_issues.py` to check whether a similar issue was historically reported and in which version. Archived fixes are triage leads, never blind patches. See `references/historical/case-studies.md` for six end-to-end protocols.

**Official sources**: [Bandwidth Profiler](https://purrnet.dev/docs/systems-and-modules/bandwidth-profiler), [Type Hash Resolver](https://purrnet.dev/docs/tools/type-hash-resolver), [Connection Events](https://purrnet.dev/docs/systems-and-modules/network-manager/connection-and-player-events), [PurrDiction Best Practices](https://purrnet.dev/docs/client-side-prediction/best-practices).

| Symptom | Procedure in order | Do not do |
|---|---|---|
| `ServerRpc` not received | spawned identity → owner/`NetworkRules` → auth/`PlayerID` → transport/observer → signature/ILPP | disable `requireOwnership` without authority checks |
| Host duplications | `OnSpawned(bool asServer)` dual context → auto-start flags → `Instantiate` count → `ObserversRpc` `runLocally` | add an unreplicated local bool to hide duplicates |
| Empty world on dedicated server | world init/spawn stuck in client-only `ObserversRpc` or `isHost` check → `asServer` → headless scripts | assume local host behaves like a dedicated server |
| Server lag vs movement jitter | attach `StatisticsManager` and check **server FPS** first → single writer → buffer/interpolation → `NetworkTransform` vs `PredictedTransform` → RTT/loss | tune client smoothing while server FPS is starved, or attach two Transform writers |
| Animator trigger does not replicate | call `NetworkAnimator.SetTrigger` (not `Animator.SetTrigger` alone) → check `_animator` reference/setup | build a custom RPC before checking `NetworkAnimator` |
| Connected player sees no objects | auth → `onPlayerLoadedScene` → visibility rules/whitelist/owner → prefab registry | assume a server-spawned `NetworkIdentity` is automatically visible |
| DDOL object fails to sync | inspect `NetworkRules` `AlwaysIncludeDontDestroyOnLoadScene` → confirm scenes load via `SceneModule` | move all prefabs into DDOL as a workaround |
| Delta packing corruption | enable `Tools -> PurrNet -> Features -> Debug -> Enable Delta Validator` (`PURR_DELTA_CHECK`) → check custom `DeltaPacker` read/write symmetry → check multi-scene `PredictionManager` | blindly disable delta packing everywhere without finding the broken type |
| Unknown type hash in serialization | open `Type Hash Resolver` → verify assembly reference, packer registration, ILPP/stripping | invent a `BitPacker` signature |
| Dropped message / packet > MTU | profile drops in Bandwidth Profiler (save/load trace on headless) → split payload → pick channel or `SyncBigData` | send large payloads every frame over RPC |
| Sound/VFX plays multiple times in prediction | move audio/VFX out of `Simulate` → use `PredictedEvent` / `isVerifiedView` / `UpdateView` / `LateUpdateView` | leave non-idempotent effects inside `Simulate`/`LateSimulate` |
| Predicted projectile spawns then disappears | verify `hierarchy.Create` inside `Simulate` (never raw `Instantiate`) → server `INPUT` relay → cooldown validation | make the client authoritative over hits/spawns |
| Memory leak / GC spikes in PurrDiction | enable `Tools -> PurrNet -> Features -> Debug -> Enable Leak Detection` (`PURR_LEAKS_CHECK`) → audit `Dispose()` on `IPredictedData` holding `DisposableList`/`Dictionary`/`Array`/`HashSet` | ignore undisposed pooled collections in `STATE`/`INPUT` |
| `SoftCorrection` oscillations | verify supported component, correction rate, policy scope, verified vs view state, and deterministic replay | use `SoftCorrection` to mask non-deterministic simulation |
| MPPM / clone roles ignored | check `NetworkManager` Start Flags (MPPM roles do not drive PurrNet) → separate Editor host vs clone client start flags | assume Unity MPPM role labels auto-start server/client |

## Minimum evidence trace

1. Exact Unity, PurrNet, PurrDiction, and addon versions + branch/commit; 2. separate server and client logs with timestamps/ticks and `StatisticsManager` server FPS; 3. type/`NetworkID`/owner/observers/scene; 4. host vs remote client vs dedicated reproduction; 5. simulated network conditions; 6. minimal patch and regression checks.
