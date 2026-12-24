# PurrDiction test matrix (not executed unless Unity tests ran)

| ID | Reproducible scenario | Observable criterion / defect hunted |
| --- | --- | --- |
| PD-01 | 2 remote clients + server (not host-only) | Owner `INPUT` → server, verified `STATE` consistent, invalid actions rejected |
| PD-02 | `UpdateInput` edge (jump/fire) between two ticks | Press captured once, neither dropped nor duplicated |
| PD-03 | Packet loss on one-shot action | `ModifyExtrapolatedInput` (client + server `v1.6.0+`) clears repeated one-shots |
| PD-04 | Forged input (`NaN`/`Infinity`, excessive speed, spam) | `SanitizeInput` + server gameplay rules reject exploits |
| PD-05 | Repeated rollback/replay of the same ticks | Zero duplicate audio, analytics, RPCs, rewards, or saves |
| PD-06 | Transform/Rigidbody mutation during `Simulate` + rewind | `GetUnityState`/`SetUnityState` or built-in bridge restores exact state |
| PD-07 | Teleport and large correction | `ResetInterpolation()` snaps cleanly with no lingering drift |
| PD-08 | Pool reuse during rollback (`pooled`/`warmupCount`) | Stable `PredictedObjectID` resolves to right instance; no stale refs |
| PD-09 | `PredictedHierarchy.Create/Delete` and `PredictedParent` under replay | Server & client topology match; late join reconstructs hierarchy |
| PD-10 | Static `PredictedModule` roster across peers | Identical creation order; no `PredictedModuleRosterMismatchException` |
| PD-11 | Dynamic `PredictedModule` created/disposed in `Simulate` | Recreates cleanly on rewind; no expired cached references |
| PD-12 | `STATE` with `DisposableList`/`Dictionary`/`HashSet`/`Array` | Deep-copied via `IDuplicate<T>`, proper `Dispose()`, zero leaks or double-free |
| PD-13 | Ownership transfer, reconnect, and host migration (`v1.5.0+`) | Policy & input owner transfer cleanly; `onPromotedToServer` / `IsAwaitingMigrationRejoin` keep world intact |
| PD-14 | `FullPrediction` vs `PredictedIfOwned` vs `ServerRelay` | Timelines (adaptive relay clock `v1.6.0+`) and CPU cost match gameplay role |
| PD-15 | `SoftCorrection` and unsupported fallback | Fallback to `ServerRelay` identified; never used for hit validation |
| PD-16 | 30/60/120 FPS vs 30/60 tick rates | Identical gameplay; zero `Time.deltaTime` dependencies in `Simulate` |
| PD-17 | 0/100/250 ms RTT + jitter + packet loss | Extrapolation tuned; overshoot and correction rate measured |
| PD-18 | Late join and disconnect/reconnect | Predicted prefabs, `PredictedViewAttachment`, and durable state reconstruct cleanly |
| PD-19 | PurrDiction `>= 1.4.0` mirrored `NetworkIdentity` | UI/chat RPCs work; predicted gameplay isolated; mirrored ownership/visibility match |
| PD-20 | PurrDiction `< 1.4.0` legacy fixture | Do not assume automatic mirroring or `>= 1.4.0` lag compensation |
| PD-21 | Lag-compensated hitscan (`>= 1.4.0`, relayed rewind `>= 1.5.0`) | Server checks `predictionManager.lagCompensation` at bounded `lagCompensationTick`; relayed targets rewound to viewer time |
| PD-22 | Bandwidth & tick profiler capture | Tick cost, snapshot bytes, and correction frequency recorded |
| PD-23 | Cross-architecture strict determinism | `DeterministicIdentity` with `SoftFloat` (`sfloat`/`SVec*`) or `FixedPoint` (`FP`/`FPVec*`) |

## Delivery gates

- Static: `scripts/guard_predicted_code.py <PROJECT>` plus manual BP-01..BP-10 audit.
- Unity compilation: verified packages, `.asmdef`, codegen, and target IL2CPP build.
- Runtime verification: PD-01..PD-23 as applicable to the feature; never claim "production ready" without profiling and remote tests.
