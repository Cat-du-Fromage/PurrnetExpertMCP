# Indicative Timeline of Stray Help Archive — DO NOT use as a "latest" guide

**Archived source only**: `docs/changelogs/versions.md` and `docs/raw/updates.txt` at `e6140a571228044fe670b500e245f6bb370b2e06`. Versions and dates below are **investigation clues**, not proof a fix applies or remains bug-free in the installed package.

| PurrNet Core version | Archived incident / milestone | Current diagnostic question |
|---|---|---|
| 1.2.0 | `ObserversRpc(runLocally: true)` double call on host; Steamworks util dependency removed | Is this a dual-context host callback rather than a duplicate RPC? |
| 1.2.1 | Client duplicate spawns; host default owner skipped; WebTransport transform jitter; `GameObject`/`Transform` writers added | Is `Instantiate` called twice, or is another writer moving the transform? |
| 1.2.3 | Reference-type `SyncVar<T>` null exception; host `NetworkReflection`; `GetLocalPlayer` IL error | When are modules initialized? What serializer handles `T`? |
| 1.3.2 | BitPacker array size; `SyncDictionary` serialization; `StatisticsManager` on-screen display added | Are K/V packers registered and `StatisticsManager` enabled? |
| 1.3.3 | Scene load/cleanup; `PlayerSpawner` scene; `isOwner` false during `OnDespawned` (expected); `NetworkAnimator` hash exclusion | Scene loaded vs membership? Is `isOwner == false` on teardown expected? |
| 1.4.0 | Spawning rework (unrestricted parenting), automatic pooling, Authentication, `SyncQueue`, open-source relay | Are parenting/pooling hooks aligned with installed hierarchy rules? |
| 1.5.0 | Late-join `SyncList`; double `OnTick`; FixedUpdate separated from network tick; Disposable serialization | Check authoritative server state, observers, subscriptions, and host role. |
| 1.6.0–1.7.2 | Delta compression basics; WebGL delta/IL build fixes (1.7.2); host despawn events (1.7.1) | Does WebGL/IL2CPP log a delta packer or codegen error? |
| 1.8.0–1.8.3 | Host `ServerRpc` duplicate; Collider Rollback; `IBufferWriter` ILPP (1.8.1); DDOL default `false`, `EvaluateVisibility`, `dynCall` (1.8.2); `LocalMode`/`StartHost` (1.8.3) | Are channels, DDOL rules, and visibility re-evaluation configured? |
| 1.9.3–1.10.2 | Premature buffered RPC & `SyncVar` stop-sending (1.9.3); `SyncArray` & Composite shutdown (1.10.0); `NetworkTransform` non-controller update (1.10.2) | Does the recipient observe the spawned identity? Who controls transform? |
| 1.12.1–1.12.4 | MIT license; OpenUPM rename (remove & reinstall); **UniTask dependency removed**; `AlwaysIncludeDontDestroyOnLoadScene`; `ServerOnly`; `DontPack`; v1.12.1 ownership regression + Composite "server already started" fixed (1.12.2); `NuGetForUnity.dll` ILPP loop & server FPS stats (1.12.4) | Missing explicit UniTask install? Duplicate package? DDOL rule disabled? |
| 1.13.2–1.14.0 | `GetClientPlayload` renamed `GetClientPayload`; Disposable leak checker; version validator; `SetDirty`; tuples/stripping (1.13.2); WebTransport force IPv4/WebGL license crash & `SyncVar` equality regression (1.14.0) | Does override signature match? Is `SetDirty()` called for in-place mutations? |
| 1.15.0–1.16.0 | `NetworkBones` (1.15.0); `PlayerIdentity<T>`, `PurrTransport` UDP, `HierarchyV2.onPreSpawn`, Delta Validator (now `Tools -> PurrNet -> Features -> Debug -> Enable Delta Validator`, `PURR_DELTA_CHECK`) (1.16.0) | Run Delta Validator for packing mismatches; check `onPreSpawn` for DI. |
| 1.17.0–1.18.0 | `ValidatedSyncVar<T>`, `IDuplicate<>`, DDOL order fix (1.17.0); `SyncBigData`, server `TargetRpc`, `SteamTransport` lingering state, `NetworkBones` MTU, same-tick dual-join spawn (1.18.0) | Check installed source support, MTU limits, and Steam stop/restart cleanup. |
| 1.19.0–1.19.1 | `NetworkAudioSource`, `NetworkRigidbody`, UTP Relay, Steam ID lookup, Addressables, `Awake` before module registration, delta MTU/hash collision fixes (1.19.0); IL2CPP/stripping build fixes (1.19.1, Feb 2026) | Verify module init in `Awake`/`OnInitializeModules` and IL2CPP build logs. |
| 1.20.0 | Unreliable `NetworkTransform`, supercharged `NetworkRigidbody`, unreliable MTU fragmentation, `PurrTransport` NAT P2P, Nakama, `GlobalNetworkID`/`SyncLazyRef`, `OnSerialize`/`OnDeserialize`, Addressables unified | Do not assume pre-1.20 bugs explain modern issues; verify on installed build. |

## PurrDiction archive timeline (independent versioning)

Never compare `dev.purrnet.purrdiction` versions against `dev.purrnet.purrnet` core versions, and never assign `>= 1.4.0` PurrDocs features to `1.3.3`:
- **1.1.0** (02/09/2025): `OnViewOwnerChanged`, `PredictedPhysicsCallbacks`, sleeping rigidbodies rollback fix, `PredictedHierarchy.Create` inside `LateAwake`, pool RB velocity reset, `PredictedStateMachine` re-entry.
- **1.2.0** (17/10/2025): `FP`/`sfloat` math, `LateSimulate`/`SimulationStart`, **Domain Reload disabled fix**, server control for bot owners.
- **1.2.1** (18/11/2025): `DeterministicIdentity`, **interpolated state disposable memory leak fix**, input disposal, `PredictedRandom` small-value fix.
- **1.2.2** (18/12/2025): `PredictedModules`, multi-scene `PredictionManager` delta packing fix, `isController` pre-ready fix, `verifiedState` fix.
- **1.2.3** (21/02/2026): Global predicted random/seed, `LateUpdateView`, **`LateSimulate` after physics pass**, inputs prepared before simulation, predicted pool events, predicted state machine late-join.
- **1.3.3** (17/08/2026): Unreliable syncing rework (50%+ loss), prediction policies (`PredictedIfOwned`), visibility (`HideFrom`/`ShowTo`), `PredictedParent`, `AddTorque` inertia fix, **warning on runtime spawns without `hierarchy.Create`**.

Legacy `BlenMiner/PurrNet` URLs, denials of built-in voice (PurrVoice) / Dissonance / Steam ID lookup, "dev-only PurrTransport", and archive "latest" labels are non-normative. Always inspect the resolved `package.json` and official release notes for that commit.
