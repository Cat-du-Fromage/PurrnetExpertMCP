# PurrDiction: one-shot commands, extrapolation, and replay-safe effects

**Sources**: `client-side-prediction/input-handling.md`, `best-practices.md`, `multi-identity-interactions.md`, `flow.md`, `security.md`.

## The concrete risk

`Input.GetKeyDown` only fires on a single Unity render frame, whereas `GetFinalInput` runs once per simulation tick. Reading button presses only in `GetFinalInput` drops taps between ticks. Conversely, repeating `fire = true` when extrapolating a dropped packet duplicates one-shot actions.

## Illustrative pattern (not compiled in Unity)

```csharp
// INPUT must be an IPredictedData struct implementing Dispose().
protected override void UpdateInput(ref PlayerInput input)
{
    input.jump |= Input.GetKeyDown(KeyCode.Space);
}

protected override void GetFinalInput(ref PlayerInput input)
{
    input.move = new Vector2(
        Input.GetAxisRaw("Horizontal"),
        Input.GetAxisRaw("Vertical"));
}

protected override void SanitizeInput(ref PlayerInput input)
{
    input.move = Vector2.ClampMagnitude(input.move, 1f);
}

protected override void ModifyExtrapolatedInput(ref PlayerInput input)
{
    input.jump = false;
}
```

Verify `PlayerInput`, the base class, and your installed PurrDiction version. **Starting in PurrDiction `v1.6.0`, the server also invokes `ModifyExtrapolatedInput` when extrapolating missing/skipped client inputs**, so clearing one-shots here protects both remote clients and the server.

## Robust fire sequence & `PredictedEvent`

1. **Local capture**: accumulate edges in `UpdateInput`, or use a monotonic command counter to distinguish consecutive shots reliably across packet loss.
2. **Continuous axes**: sample in `GetFinalInput`; keep `INPUT` compact (prefer nullable fields for sparse inputs like camera `Quaternion?`).
3. **Validation**: clamp ranges and reject `NaN`/`Infinity` in `SanitizeInput`, and validate cooldowns, ammo, ownership, and range against authoritative server `STATE`.
4. **Extrapolation**: clear one-shots in `ModifyExtrapolatedInput`; never gate `STATE` mutations inside `Simulate` behind `!isCatchingUpFrames`.
5. **Spawning**: create projectiles via `predictionManager.hierarchy.Create` inside `Simulate`.
6. **Presentation**: drive audio, trails, and UI feedback via **`PredictedEvent` / `PredictedEvent<T1..T16>`** (supports 0–16 type arguments, `PredictedEventMode`, and **`ResetDeliveryHistory()`** on pool/scene reset), `UpdateView`/`LateUpdateView`, or `predictionManager.isVerifiedView`.

## Tests

- Tap and release between two simulation ticks.
- Drop an input packet carrying a shot and confirm neither duplication nor unintended drop after reconciliation.
- Hold a one-shot button under high Repeat Input Factor and server extrapolation (`v1.6.0+`).
- Replay a reward tick three times: zero duplicate RPCs, SFX, or currency grants; test `ResetDeliveryHistory()` on pooled actors.
- Send forged `move = (Infinity, NaN)` and continuous `fire = true` every tick: server rejects illegal damage.
