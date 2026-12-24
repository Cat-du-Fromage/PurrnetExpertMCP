# Choose existing PurrNet components before hand-writing network replication

Official docs in `plug-n-play-components/` (plus `client-side-prediction/built-in-components/`).

| Need | Classic PurrNet | PurrDiction alternative |
| --- | --- | --- |
| Pose | `NetworkTransform` (+ `AdaptiveSyncLevel`) | `PredictedTransform` |
| Rigidbody / Rigidbody2D | `NetworkRigidbody` / `NetworkRigidbody2D` | `PredictedRigidbody` / `PredictedRigidbody2D` |
| Animator parameters + triggers | `NetworkAnimator` (triggers via `SetTrigger`) | Drive `Animator` in `UpdateView` from predicted view state |
| Skeletal/bone pose | `NetworkBones` | Verify suitability of predicted view renderer |
| Audio playback | `NetworkAudioSource` | View-only / `PredictedEvent` for replay safety |
| Generic property & method sync | `NetworkReflection` (properties + reflected RPC methods) | Predicted `STATE` if gameplay-critical |
| Runtime state machine | `PurrNet.StateMachine.StateMachine` + `StateNode` | `PredictedStateMachine` + `PredictedStateNode` |
| Toggle local objects/scripts by owner | `NetworkOwnershipToggle` | Predicted owner/controller view gating |
| Toggle objects/scripts by server role | `NetworkServerToggle` | `isServer` / server-side view gating |
| Distance-based send-rate throttling | `NetworkLOD` (`NetworkLODProfile`, `ILODScheduler`) | Prediction policies / `PredictedVisibility` |
| Auto player spawning | `PlayerSpawner` (`IProvideSpawnPoints`) | `PredictedPlayerSpawner` |
| View-only attachment to moving body | Standard child / `NetworkTransform` (`syncParent`) | `PredictedViewAttachment` (view-only) vs `PredictedParent` (gameplay) |
| Lag-compensated hitboxes | `ColliderRollback` (+ `RollbackModule`) | `ColliderRollback` + `predictionManager.lagCompensation` |

**Ask before custom netcode:** Can a built-in component do this? Do its authority model, bandwidth, and late-join semantics fit? Are two components writing the same Transform/field? Does the installed version match the docs? Test with two remote clients, not only host.
