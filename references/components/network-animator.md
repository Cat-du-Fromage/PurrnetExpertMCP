# NetworkAnimator

Official: `plug-n-play-components/network-animator.md`.

- Assign the target `Animator` in `NetworkAnimator`'s `_animator` Inspector slot (commonly on the same GameObject, or a child/rig object) or switch it at runtime via `networkAnimator.SetAnimator(Animator)` (useful for pooling or runtime model swaps).
- **Auto-sync vs Triggers**: `_autoSyncParameters` (`autoSyncParameters`, default `true`) automatically synchronizes regular Animator parameters and layer weights (excluding names in `_dontSyncParameters`). **Animator triggers are not synced automatically** because Unity consumes them before the next tick — always trigger them through `NetworkAnimator.SetTrigger("Action")` (or hash overload) and `ResetTrigger(...)`. Direct wrapper methods (`SetFloat`, `SetBool`, **`SetInteger`**, `Play`, etc.) are available when `_autoSyncParameters` is `false`. Note: **`SetInt` is `[Obsolete("Use SetInteger instead")]`** — prefer `SetInteger`.
- Authority defaults to `_ownerAuth = true` (owner if present, otherwise server). Distinguish visual-only animations driven by synced state from authoritative gameplay transitions. For PurrDiction, do not use classic `NetworkAnimator` as a simulation source; drive `Animator` parameters in `UpdateView` from predicted view state.
- Test 2 remote clients, late join for persistent parameters, triggers under packet loss, ownership transfer, and host mode (`v1.25.0+` fixed host overwriting client animator state).

## Pedagogical example (not compiled in Unity)

```csharp
[SerializeField] private NetworkAnimator _networkAnimator;

private void PlayAttackAnimation()
{
    // Call from the authoritative peer (owner when _ownerAuth is true, otherwise server).
    _networkAnimator.SetTrigger("Punch");
}
```

See also `assets/unity/ExampleNetworkAnimator.cs` (**uncompiled**). Do not convert every animation to manual RPCs when `NetworkAnimator` fits.
