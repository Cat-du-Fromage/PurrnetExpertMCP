# PurrDiction Recipes — controller, shooting, rollback, spawning, and views

**Sources**: [Best Practices](https://purrnet.dev/docs/client-side-prediction/best-practices), [Input](https://purrnet.dev/docs/client-side-prediction/input-handling), [State](https://purrnet.dev/docs/client-side-prediction/state-handling), [Hierarchy](https://purrnet.dev/docs/client-side-prediction/predicted-hierarchy), [Lag Compensation](https://purrnet.dev/docs/client-side-prediction/lag-compensation), [Views](https://purrnet.dev/docs/client-side-prediction/views-and-interpolation). Code is **illustrative and not Unity-compiled**; verify installed PurrDiction version (`>= 1.4.0` / `>= 1.6.0`).

## 1. Controller `INPUT` vs `STATE`

```csharp
using PurrNet.Prediction;
using UnityEngine;

public struct MoveInput : IPredictedData
{
    public Vector2 move;
    public bool jump;
    public void Dispose() { }
}

public struct MoveState : IPredictedData<MoveState>
{
    public Vector3 position;
    public Vector3 velocity;
    public float cooldown;
    public void Dispose() { }
}
```

`INPUT` carries controller intent; `STATE` holds everything affecting future simulation ticks. Copy mutable Inspector fields into `STATE` before they influence ticks.

**Responsibility sketch**:

```text
UpdateInput: accumulate frame-level edges (jump |= WasPressedThisFrame).
GetFinalInput: sample continuous axes once per simulation tick.
SanitizeInput: clamp [-1,1], reject NaN/Infinity; enforce limits server-side too.
ModifyExtrapolatedInput: clear one-shots (jump = false, fire = false) on client AND server (v1.6.0+).
GetInitialState: complete snapshot including cooldowns and PredictedRandom.
Simulate(INPUT, ref STATE, delta): deterministic tick mutation; NEVER read UnityEngine.Input.
GetUnityState / SetUnityState: bridge Transform/Rigidbody fields not already covered by built-ins.
UpdateView(viewState, verified): render pose/Animator/FX; never mutate gameplay state.
```

Keep `Time.deltaTime`, `Time.time`, `UnityEngine.Random`, and irreversible side effects out of `Simulate`/`LateSimulate`. Drive audio/VFX/UI from `PredictedEvent`, `UpdateView`/`LateUpdateView`, or `predictionManager.isVerifiedView`.

## 2. Projectiles and hitscan

- **Predicted spawning**: send fire intent in `INPUT`, validate ammo/cooldown/owner in `STATE`, and call `predictionManager.hierarchy.Create` inside `Simulate`. Prefer a **monotonic counter** over a boolean for rapid one-shot spawns under packet loss. Calling `Create` from client UI outside `Simulate` is speculative and can disappear on reconcile.
- **Server-driven spawning (non-predicted)**: a UI button calls `[ServerRpc]` on an authorized classic/mirrored `NetworkIdentity` (outside `Simulate`), and the server calls `hierarchy.Create` (visible after RTT).
- **Hitscan (`>= 1.4.0`)**: call `predictionManager.lagCompensation.Raycast(lagCompensationTick, ray, out hit, range, mask)` inside `Simulate` against `ColliderRollback` targets (in `v1.5–1.6+`, relayed targets are automatically rewound to where the firing client saw them). Never confuse `lagCompensationTick` with classic `NetworkIdentity.rollbackTick`.

## 3. Object references, parenting, and view attachment

- Store `PredictedObjectID` or `PredictedComponentID` (`==`/`!=` in `v1.5.0+`) in `STATE`, **not** `GameObject`/`Transform` pointers. Resolve via `TryGetGameObject` / `TryGetComponent<T>` / `TryGetIdentity` and handle missing lookups.
- Use `PredictedParent` for rollback-replicated gameplay reparenting; use **`PredictedViewAttachment`** (`v1.5.0+`) for view-only visual pinning to another predicted body.
- Prefer `PredictedGameObject.SetActive(bool)` over `Delete`/`Create` for reversible toggling.

## 4. Prediction policy selection

| Role | Policy | Why |
| --- | --- | --- |
| Player pawn | `PredictedIfOwned` | Local owner predicts; remotes follow adaptive relay clock (`v1.6.0+`) |
| Competitive melee/collision actor | `FullPrediction` | Exact historical collision coherence |
| Cosmetic debris / props | `SoftCorrection` (if `supportsSoftCorrection`) | Smooth convergence; never for hit validation |
| Server-driven AI / hazards | `ServerRelay` | Avoids client replay cost when RTT is acceptable |
| Local vehicle + smooth remotes | `PredictedIfOwnedWithSoftFallback` | Full owner prediction + soft fallback for supported components |

Verify `NetworkIdentity` mirroring by version (`>= 1.4.0` automatic via `PredictedNetworkMirror`; `PredictedIdentitySpawner` is `[Obsolete]`).

## 5. Verification checklist

Test 2 remote client builds, host vs dedicated server, 0/100/250 ms RTT, 30 ms jitter, packet loss, repeated one-shot inputs under loss (client & server extrapolation), spawn/delete/reparent under rollback, pool reuse (`pooled`/`warmupCount`), ownership transfer, host migration, and teleports (`ResetInterpolation`).
