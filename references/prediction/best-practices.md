# Mandatory PurrDiction contract (BP-01 to BP-10)

**Source**: `client-side-prediction/best-practices.md`. Read together with `references/purrdiction-best-practices.md` BEFORE editing any predicted simulation. This table is a quick router; always confirm signatures in the installed PurrDiction package.

| BP | Requirement | Implementation guide / tests |
| --- | --- | --- |
| 01 | Every mutable value affecting future ticks lives in `STATE` | `input-and-state.md`, `lifecycle-and-rollback.md` |
| 02 | `GetInitialState`, `GetUnityState`, `SetUnityState` bridge Unity state | `lifecycle-and-rollback.md` |
| 03 | `Simulate`/`LateSimulate` are replay-safe; defer presentation effects | `lifecycle-and-rollback.md` |
| 04 | No RPC/`SyncVar`/`Instantiate`/`NetworkTransform` inside predicted simulation | `hierarchy-and-parenting.md`, `visibility-and-interactions.md` |
| 05 | Use tick `delta`, `PredictedTime`, `PredictedRandom` (never `Time.*`/`UnityEngine.Random`) | `deterministic-identity.md` |
| 06 | Capture edges (`UpdateInput`), sanitize (`SanitizeInput`), clear extrapolated one-shots (`ModifyExtrapolatedInput` on client & server `>= 1.6.0`), validate server-side | `input-and-state.md`, `one-shot-input-and-events.md` |
| 07 | Pick minimal `PredictionPolicy` per role (`FullPrediction`, `PredictedIfOwned`, `ServerRelay`, `SoftCorrection`, `PredictedIfOwnedWithSoftFallback`) | `prediction-policies.md` |
| 08 | Dispose & deep-copy `Disposable*` (`List`/`Dictionary`/`HashSet`/`Array`) via `IDuplicate<T>` | `memory-and-pooling.md` |
| 09 | Store `PredictedObjectID`/`PredictedComponentID` (`==`/`!=` in `>= 1.5.0`), `PredictedParent` vs `PredictedViewAttachment` | `hierarchy-and-parenting.md` |
| 10 | Test host, 2 remote clients, dedicated server, RTT/loss, rollback, pooling, teleports, host migration, late join | `references/purrdiction-test-matrix.md` |

**Nuance**: Outside `Simulate`, a `[ServerRpc]` on a classic/mirrored `NetworkIdentity` may request the server to create a predicted object via `hierarchy.Create` (server-driven with RTT, not locally predicted). In PurrDiction `>= 1.4.0`, `NetworkIdentity` inside predicted prefabs mirrors automatically (`PredictedIdentitySpawner` is `[Obsolete]`).

For every response containing prediction code, report BP-01..BP-10 status (Verified / N/A / Unverified / Defect). Never declare validated without Unity compilation and remote rollback testing.
