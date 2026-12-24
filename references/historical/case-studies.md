# Case Studies: Symptom → Discriminating Test

Each case is a **diagnostic protocol**, not a generic bug report. Verifying the installed package version and C# signatures remains mandatory.

## Case A — "My RPC runs twice on the host"

**Archive**: Stray Help `QUICK_REFERENCE` notes a v1.2.0 fix for `ObserversRpc(runLocally: true)` on host, and v1.8.0 notes a host `ServerRpc` duplicate fix.

- Separate three hypotheses: (1) old bug on a genuinely pre-fix package; (2) code invoked once for server AND once for local client on a host; (3) two RPC calls or two active `NetworkManager` instances.
- Log both *call site* and *execution body* with `asServer`, `isOwner`, `runLocally`, and recipient. On a `NetworkBehaviour` using `OnSpawned(bool asServer)`, check both paths and confirm required server state does not live only inside a client-side `ObserversRpc`.
- Test the same build as host AND as dedicated server + two clients. **Never** remove `runLocally: true` without verifying whether a dedicated server depends on that logic running locally.
- Validation: method executes once per intended recipient; authoritative server state works with zero local clients.

## Case B — "A late-joining client has an empty inventory"

**Archive**: Historical v1.5.0 `SyncList` late-join fix, plus `SyncVar`/collection reconnect and pooling fixes up to v1.20.0.

- Capture authoritative server collection contents **before** join, owner, `ownerOnly`, write authority, item serializers, observer visibility, and scene load state.
- Discriminating test: owner client vs non-owner client; client connected before vs after spawn; `ownerOnly` must hide private data from non-owners; `OnObserverAdded`/initial snapshot must populate authorized recipients.
- On ownership transfer, the previous owner may **retain the last locally observed copy** — explicitly clear sensitive data before transfer if required rather than assuming an automatic local purge.
- Validation: accurate inventory for late joiner and new owner, no leak to third parties, and clean state after pooling reuse.

## Case C — "Player spawns in the wrong scene / RPC arrives before scene load"

**Archive**: `PlayerSpawner` scene fix (v1.3.3), premature buffered RPC fix (v1.9.3), DDOL rules (v1.12.1/v1.17.0), and scene catch-up overhaul (v1.20.0).

- Separate scene membership (`onPlayerJoinedScene`), **completed scene load** (`onPlayerLoadedScene`), object observation (`OnObserverAdded`), and initial spawn payload.
- Inspect `NetworkScenePrefabs` / `NetworkSceneAssets`, instantiation scene, Build Settings, `AlwaysIncludeDontDestroyOnLoadScene` rule (for DDOL objects), and global registry priority.
- Avoid magic `WaitForSeconds` delays: rely on readiness events, durable sync state, or custom spawn payload hooks (`OnSerialize`/`OnDeserialize`) where supported by the installed version.
- Validation: two clients loading scenes in different orders, late join, unload/reload, and visibility filtering.

## Case D — "My player jitters: WebTransport, NetworkRigidbody, or NetworkTransform"

**Archive**: WebTransport/`NetworkTransform` fix (v1.2.1), non-controller update (v1.10.2), and unreliable `NetworkTransform`/`NetworkRigidbody` overhaul (v1.20.0); 2026 dev answers emphasize checking server FPS first.

- First attach `StatisticsManager` and check **server FPS** to rule out server/host CPU starvation before tuning interpolation.
- Separate classic PurrNet (`NetworkTransform`/`NetworkRigidbody`) from PurrDiction (`PredictedTransform`/`PredictedRigidbody`, which requires `prediction/best-practices.md`).
- Measure: single writer (owner vs server), competing writers (`NetworkTransform` + `Rigidbody`/`CharacterController`), interpolation buffer, packet loss/RTT, WebSocket vs UDP, update timing, and MTU/fragmentation.
- Test: straight-line movement, reparenting, teleporting, and ownership handoff across host, remote client, and WebGL.
- Validation: stable server FPS, smooth remote motion after late join/reconnect, and Bandwidth Profiler trace.

## Case E — "Plugins or builds fail: Steam CS1061, GetClientPayload, UniTask, IL2CPP"

**Archive**: FAQ suggests restarting Unity for Steamworks CS1061; v1.12.1 removed bundled `UniTask` and renamed the OpenUPM package; v1.13.2 renamed `GetClientPlayload` → `GetClientPayload`; v1.19.1 patched IL2CPP/stripping builds.

- Capture the exact C#/ILPP error text and file/line, Unity version, `.asmdef` references, `Packages/manifest.json` (including explicit `UniTask` if used), backend (Mono/IL2CPP), and stripping level.
- In authenticators, verify the installed `AuthenticationBehaviour<T>` override signature (`GetClientPayload` vs legacy typo).
- Restarting Unity/Hub can clear stale Steamworks import cache, but will not fix a missing dependency, duplicate Asset Store/UPM install, or incompatible SDK version.
- Validation: clean Editor compile, target platform build (IL2CPP/dedicated), and runtime smoke test.

## Case F — "A predicted projectile spawns and then disappears"

**Archive**: PurrDiction v1.1.0–v1.3.3 fixed hierarchy, pooling, input order, and added warnings for runtime spawns without `hierarchy.Create` (v1.3.3), but never assume an old bug explains a live despawn.

- Verify spawn is requested via `INPUT`, executed inside `Simulate` via `hierarchy.Create` (never raw `Instantiate`), and confirmed by **server simulation**; spawning from Unity UI/Update creates an unsynced speculative object.
- Confirm restorable `STATE`, `PredictedObjectID` references, `ModifyExtrapolatedInput` for one-shot triggers, prediction policy, and deterministic trajectory; check Disposable leak checker for `IPredictedData` collections.
- Check `NetworkIdentity` mirror behavior against the installed `dev.purrnet.purrdiction` version separately from PurrNet core.
- Validation: host, remote client, artificial loss/jitter, late join, spawn/replay/delete, and rollback collisions.
