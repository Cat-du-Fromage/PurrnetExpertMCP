# Minimal multiplayer test matrix

| Test | What to verify |
| --- | --- |
| Listen host | `OnSpawned(bool asServer)` runs for both roles without duplicating gameplay logic |
| 2 remote clients + dedicated server | Owner vs non-owner authority; RPCs reach only intended targets/observers |
| Late join (client 2 joins mid-match) | Spawned hierarchy, durable Sync Types, visibility, and initial state agree |
| Disconnect / reconnect / kick | Cleanup (`SceneCleanupMode`), cookie identity restore, `ClientDisconnectInfo.wasKicked`, ownership |
| Host migration (when enabled) | Returning players keep `PlayerID` & single avatar; `onHostMigrationRosterSettled` fires cleanly |
| Unauthorized client | Cannot invoke privileged RPCs, spawn disallowed prefabs, or overwrite server state |
| Despawn / scene transitions | No ghost objects, stale references, or duplicate subscriptions |
| Standalone / IL2CPP build | Identical behavior outside Unity Editor (serializers, stripping, Client-Only Builds) |
| Simulated latency / packet loss | No hidden ordering/reliability assumptions on unreliable channels; MTU behavior verified |

Always state explicitly what was actually tested vs only proposed. C# compilation alone is not network verification.

## Additional PurrDiction tests

For `PredictedIdentity` / `PredictedModule` / rollback / lag-compensation work, the classic matrix above is not sufficient: also run **`references/purrdiction-test-matrix.md`** (PD-01..PD-23) covering tick replay, ownership transfer, simulated RTT/loss, pooling, spawn/despawn under rollback, memory/disposal, and installed PurrDiction version gates.
