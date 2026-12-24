# Unity C# Patterns — opt-in, not automatically installed

These files are **standalone educational examples written for this skill**. They are **not** Edgegap deployment templates and have **not been compiled against Unity** here. Before copying them into a project:

1. Check the signatures in `Assets/PurrNet/Runtime/` or `Packages/dev.purrnet.purrnet/` of your installed revision.
2. Copy only the file you need into your Unity project's `Assets/` folder and adjust namespace / `.asmdef` references.
3. Attach the script to a GameObject with a configured `NetworkIdentity` matching your `NetworkRules`. Verify prefab registration and ownership in Unity.
4. Test in host mode and then with two remote clients; never declare production-ready without explicit server validation and profiling.

## Pattern 1: `ExampleNetworkCounter.cs`

Minimal example of a **client intent** sent to the server via `[ServerRpc]` followed by durable `SyncVar<int>` replication. Under strict `NetworkRules`, only the authorized owner should invoke it; this demo is **not** spam-resistant and does **not** replace gameplay validation.

## Pattern 2: `ExampleWorldSeed.cs`

Example of server initialization and seed broadcast with `[ObserversRpc(runLocally: true, bufferLast: true)]`. Demonstrates host vs dedicated server separation and late join. For real games, keep authoritative state on the server and choose the right sync mechanism; a single seed does not represent full world state.

Sources to verify:
- https://github.com/PurrNet/PurrDocs/blob/main/systems-and-modules/remote-procedure-call-rpc/README.md
- https://github.com/PurrNet/PurrDocs/blob/main/systems-and-modules/network-modules/sync-types/syncvar.md
- https://github.com/PurrNet/PurrDocs/blob/main/systems-and-modules/network-identity/networkbehaviour.md

### PurrDiction note

**No full compiled PurrDiction controller template is bundled here.** Predictive signatures evolve across releases; read `references/purrdiction-best-practices.md` and the installed PurrDiction source before authoring a controller. Derive controllers from the installed package's `Prebuilt/` samples rather than unverified snippets.

## Additional examples (not Unity-compiled)

- `ExampleNetworkAnimator.cs` demonstrates `NetworkAnimator.SetTrigger("Punch")`; ensure the caller holds authority (`_ownerAuth` owner or server). Plain `Animator.SetTrigger` is not automatically synchronized.
- `ExamplePredictedData.cs` shows `IPredictedData` / `IPredictedData<T>` input and state *shapes* only; it is not a full controller and omits rollback, Animator view updates, and input sanitization. Use `references/prediction/real-world-recipes.md` and installed PurrDiction source before implementing.

**Provenance:** Adapted from official API documentation and verified against PurrNet `v1.27.0` / PurrDiction `v1.6.0` signatures, but not compiled inside Unity in this repository. Treat as learning aids.
