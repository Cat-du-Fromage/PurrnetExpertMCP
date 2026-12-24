# PurrDiction recipes (educational shapes, not a compiled template)

Do not copy a single "universal" predicted controller blindly: exact signatures and dependencies vary across PurrDiction releases (`< 1.4.0`, `1.4.x`, `1.5.x`, `1.6.x+`). Follow this order:
1. Read `references/prediction/best-practices.md` and `references/prediction/input-and-state.md`.
2. Inspect `client-side-prediction/predicted-identities.md` and `input-handling.md` in PurrDocs.
3. Verify installed `PredictedIdentity<INPUT, STATE>` and `IPredictedData<T>` signatures (and `Prebuilt/` samples) in `Packages/dev.purrnet.purrdiction/`.
4. Apply `references/prediction/hierarchy-and-parenting.md`, `physics-and-collisions.md`, `prediction-policies.md`, and `lag-compensation.md` as needed.
5. Test host + 2 remote clients, rollback, late join, pooling (`pooled`/`warmupCount`), and jitter/loss.

`assets/unity/ExamplePredictedData.cs` illustrates `IPredictedData` input/state struct shapes only and is not Unity-compiled in this repository.
