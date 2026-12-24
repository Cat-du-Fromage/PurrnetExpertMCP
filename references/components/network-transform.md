# NetworkTransform: pose, authority, interpolation, adaptive sync

Official: `plug-n-play-components/network-transform.md` and `plug-n-play-components/network-transform/adaptive-sync.md`.

## Decision & defaults
- Use **NetworkTransform** for classic PurrNet `NetworkIdentity` pose (position/rotation/scale and optionally parent). For physics-driven pose choose **NetworkRigidbody** (2D/3D), and for PurrDiction choose **PredictedTransform** / **PredictedRigidbody**. Never let two components drive the same Transform.
- Inspector defaults: **`_ownerAuth = true`** (controlling owner; `false`: server), **`_syncParent = true`** (requires a spawned `NetworkIdentity` parent), **`_adaptiveSynchronization = AdaptiveSyncLevel.Balanced`**, built-in `maxSendInterval = 0.3s`. Align authority with `NetworkRules` and server validation.
- Choose `InterpolationTiming` matching movement consumers. Tune min/max buffer for latency/jitter; avoid running `CharacterController.Move` on observer peers.
- **Runtime control APIs**: `ForceSync()` (forces an immediate pose send), `ClearInterpolation()` (resets interpolation buffer on teleports), `StartIgnoringParentChanges()` (temporarily ignores reparenting during transitions), and `ResetTolerances()`.
- **Floating origin / large worlds (`v1.20.0+`)**: implement `INetworkTransformPositionTransform` and wire it explicitly via **`SetPositionTransform(...)`** or static **`defaultPositionTransform`** — it is **NOT auto-discovered on sibling components**.

## Adaptive sync
- Enabled by default at `AdaptiveSyncLevel.Balanced`. Levels (`AdaptiveSyncLevel`): `Off`, `Conservative`, `Balanced`, `Aggressive`, `VeryAggressive` (built-in `maxSendInterval = 0.3s`). Skips reconstructible sends while keeping tick cadence; erratic motion falls back to regular syncing.
- Runtime API: `networkTransform.adaptiveSyncLevel`, `networkTransform.adaptiveSync` (`bool` shortcut: `true` → `Balanced`, `false` → `Off`), `networkTransform.hasSyncStrategy`, `SetSyncStrategy(NetworkTransformSyncStrategy)` (`null` resets to built-in; `NetworkTransformCompositeStrategy` composes strategies).
- Custom `NetworkTransformSyncStrategy` override signature:
  `protected virtual bool TryReconstruct(in NetworkTransformSample prev, in NetworkTransformSample from, in NetworkTransformSample to, float t, ref NetworkTransformSample result)`

## Verify
1. Host, 2 remote clients, and late join: pose and parent agree.
2. Authority: non-controller cannot drive pose; test `ForceSync` / `ClearInterpolation` on teleport.
3. 100 ms latency + jitter/loss: smooth motion, no stale drift; compare `AdaptiveSyncLevel` bytes/s in Bandwidth Profiler.
