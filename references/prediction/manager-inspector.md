# PredictionManager setup, scenes, and project checklist

Official: `client-side-prediction/{installation.md,overview.md,flow.md,predicted-identities.md,scenes.md,built-in-components/README.md,views-and-interpolation.md,security.md}`.

- Confirm **both packages** (`dev.purrnet.purrnet` and `dev.purrnet.purrdiction`), versions and compatibility (PurrDiction `v1.5.0+`/`v1.6.0` requires PurrNet `>= 1.26.0-beta.6`), `.asmdef` references, included scenes, and target platforms.
- **Scene & physics rules (`scenes.md`)**:
  - **Never place `PredictionManager` in `DontDestroyOnLoad` (DDOL)** — each predicted gameplay scene has its own `PredictionManager` (`PredictionManager.TryGetInstance(sceneHandle, out world)`).
  - **Never move predicted objects across scenes via `SceneManager.MoveGameObjectToScene`**.
  - When loading additive predicted scenes, load with **`LocalPhysicsMode`** so each scene owns an isolated physics scene, and run physics queries against **`gameObject.scene.GetPhysicsScene()`** (not global `Physics.*`).
  - Note: enabling Unity physics prediction sets **`Physics.simulationMode = SimulationMode.Script` globally** across the Unity process.
- **Inspector configuration & defaults**:
  - Physics providers (2D/3D), built-in systems (`PredictedHierarchy`, `PredictedPlayers`, `PredictedTime`, `PredictedRandomSystem`), tick rate, `UpdateViewMode`, `PredictionPolicy` / `PredictionPolicyScope`, `DesyncPolicy`, **`_desyncCheckIntervalSeconds = 0.25f`**, **`_maxRelayLagCompensationSeconds = 1f`**, **`_relayViewCoverage = 0.99`**.
  - `PredictedPrefabs` supports **auto-generation** from folders; configure **`PredictedPrefab.pooled`** and **`PredictedPrefab.warmupCount`** (`PredictedPrefab.pooling` is `[Obsolete]` in `v1.5.0+`).
  - Built-in `Prebuilt/` samples (`TopDownMovement_CC`, `TopDownMovement_RB`, `RigidbodyJump`, `RigidbodyKnockback`, `RigidbodyShooter`) and profiler at **Tools → PurrDiction → Analysis → Profiler**. UI Toolkit inspectors (`PredictedIdentity`, `PredictedTransform`, `PredictionPolicySource`, `PredictionPolicyDrawer`) arrive in `v1.7.0-beta.1+`.
- Choose `PredictedIdentity<INPUT, STATE>`, `PredictedIdentity<STATE>`, `StatelessPredictedIdentity`, `StaticPredictedIdentity`, or `DeterministicIdentity<...>`; use `PredictedPlayerSpawner` for standard player spawning. Remember `LocalTransport` requires starting both server and client or `PredictionManager` will not spawn.
- Separate visuals from simulation (`UpdateView`, `LateUpdateView`, `PredictedViewAttachment`). Verify host migration (`onPromotedToServer`, `IsAwaitingMigrationRejoin`) when enabled.

**Output checklist**: Inspector components/settings, package versions, `INPUT`/`STATE` contract, scene physics isolation, replay safety, profiler captures, and measured corrections. Mark Inspector checks `NOT RUN` without Unity Editor access.
