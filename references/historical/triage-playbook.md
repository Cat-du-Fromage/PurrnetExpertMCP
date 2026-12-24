# Historical Incident-Guided Debugging — Protocol

**Activation**: Any PurrNet bug request (missing/duplicate RPC, empty `SyncVar`, ghost or duplicated object, ILPP/IL2CPP error, WebGL jitter, ownership bug, late join, scene loading, DDOL, Steamworks, prediction desync, etc.) MUST consult this guide and `tools/troubleshooting-playbook.md`. Never load all 15k Discord messages into context.

## 0. A symptom is not proof of cause

Distinguish at least five categories:
- **Historically fixed bug**: Archive changelog cites a fix in a given version; this neither proves the bug exists in a modern version nor guarantees no regression.
- **Modern regression**: The same symptom reappears on a newer version; requires a minimal reproducer, exact commit, and logs.
- **Usage / configuration**: Missing NetworkRule (e.g. DDOL), host dual-context role, wrong owner, unspawned or invisible object, unloaded scene, transport mismatch, missing packer, or MPPM Start Flags misconfiguration.
- **Expected behavior**: `isOwner` is `false` during `OnDespawned`, server/client callbacks both run on a host, predicted simulation replays ticks.
- **Stale guidance**: Legacy `BlenMiner` URL, old callback name, renamed method, or superseded product limits (e.g. PurrVoice, Dissonance, free production PurrRelay).

Never say "just upgrade" merely because a symptom resembles an archive note. Security and authority checks remain mandatory even when the archive says `Fixed`.

## 1. Evidence collection order

1. `ProjectSettings/ProjectVersion.txt`, `Packages/packages-lock.json`, resolved `package.json`, `manifest.json`, git commit hash, and `.asmdef`; check PurrNet and PurrDiction versions **independently**.
2. Topology: **host / remote client / Linux Dedicated**; `NetworkManager` Start Server/Client flags (note: Unity MPPM roles do not drive PurrNet; Start Flags do), transport, and `NetworkRules`.
3. Exact method, identity type, `asServer`, `isOwner`, owner `PlayerID`, `NetworkID`, scene, observers, `StatisticsManager` server FPS/ping, tick/timestamp, and full stack trace.
4. Minimal reproduction on the same commit, comparing host vs dedicated and clean vs degraded network.
5. Run `python scripts/historical_issues.py "<SYMPTOM>" --project <PROJECT> --json`. If needed, sync the pinned archive (`sync_stray_archive.py`) and pull bounded excerpts (`search_stray_archive.py`), never a bulk dump.
6. Verify exact signatures and behavior in installed C# source and current PurrDocs. For PurrDiction `>= 1.4.0` docs, compare only against the installed PurrDiction package version.
7. Report: (a) archive hypothesis, (b) observed evidence, (c) discriminating test, (d) minimal fix, (e) regression verification.

## 2. Diagnostic matrix

| Symptom | Historical hypothesis | Current discriminating test | Do not do |
|---|---|---|---|
| `ObserversRpc(runLocally: true)` twice | Fix v1.2.0; host `ServerRpc` fix v1.8.0 | Log invocation *and* execution with `asServer`, owner, version, target | Recommend a v1.2.0 upgrade without proof |
| Host spawns duplicate players | Old fix v1.2.1 | Trace every `Instantiate`, auto-start flags, clone setup, scene, `OnSpawned(bool)` | Add a local unreplicated bool to mask duplicates |
| `SyncVar<T>` null or stops syncing | Fix v1.2.3 / v1.9.3 / v1.14.0; `SetDirty` v1.13.2 | Stack trace, `T` packer, `Awake`/`OnInitializeModules`, spawn script, `SetDirty()` | Replace a module field after spawn |
| `SyncDictionary` / delta corruption | Improvements v1.3.2 / v1.19.0 | Check K/V packers, late-join snapshot, run `Tools -> PurrNet -> Features -> Debug -> Enable Delta Validator` (`PURR_DELTA_CHECK`) | Silently replace sync collections with RPCs |
| Empty `SyncList` on late join | Fix v1.5.0 | Inspect server contents, observer list, `ownerOnly`, `onPlayerLoadedScene` | Send an unbuffered RPC instead of durable state |
| Wrong scene / DDOL not syncing | PlayerSpawner v1.3.3; DDOL v1.8.2/v1.12.1/v1.17.0 | Check spawner scene, `SceneModule`, and `AlwaysIncludeDontDestroyOnLoadScene` rule | Put all prefabs in DDOL indiscriminately |
| Jitter on WebGL / movement | WebTransport v1.2.1; NT v1.10.2 / v1.20.0 | Check `StatisticsManager` **server FPS** first, then UDP vs WebSocket, single writer, buffer, RTT | Assume WebTransport is broken or blame client only |
| Host `OnTick` runs twice | Old fix v1.5.0 | Log tick, manager instance, `asServer`, and event subscriptions | Confuse with expected `OnSpawned(bool asServer)` dual call |
| `isOwner` is false in `OnDespawned` | Expected behavior (v1.3.3 note) | Cache owner during lifetime and trace lifecycle teardown order | File it as a framework bug |
| `GetClientPlayload` / `UniTask` compile error | Renamed `GetClientPayload` v1.13.2; UniTask removed v1.12.1 | Inspect installed `AuthenticationBehaviour<T>` override & `manifest.json` UniTask dep | Copy old Discord overrides without checking source |
| Buffered RPC missing on late join | Fix v1.9.3 / v1.20.0 | Verify spawn + observer visibility, channel, per-target `bufferLast` | Treat buffered RPCs as a substitute for durable state |
| Reconnect / pooling stale state | Changelog v1.20.0 | Trace `OnPoolReset`, `OnSpawned`, `ownerOnly`, and snapshot across 2 lifetimes | Assume a pre-1.20 bug still explains current state |
| ILPP / IL2CPP / stripping fails | v1.8.1–v1.19.1 (IBufferWriter, NuGet, tuples, stripping) | Capture full compiler/ILPP log, asmdefs, `link.xml`, backend, target | Disable all stripping/validation blindly |
| Oversized packet / MTU drops | Changelog v1.18.0 / v1.20.0 | Inspect Bandwidth Profiler drop reasons, payload size, channel, `SyncBigData` | Hardcode a universal fixed MTU |
| Predicted spawn disappears / memory leak | PurrDiction v1.1.0–v1.3.3 (`hierarchy.Create`, Disposable leak) | Verify `hierarchy.Create` in `Simulate`, server `INPUT`, Disposable leak checker, PurrDiction version | Compare PurrDiction version against PurrNet core |

## 3. Host and late-join trace baseline

Log `event, instance, tick, asServer, isOwner, localPlayer, owner, NetworkID, scene, observerCount` across host, remote client, and dedicated builds. Distinguish `onPlayerJoined` (post-authentication), `onPlayerJoinedScene` (scene membership), and `onPlayerLoadedScene` (scene loaded and ready). Subscriptions do not replay past events: check `networkManager.players` when subscribing late.

## 4. Interpreting `historical_issues.py` output

`older_than_claimed_fix`, `at_or_after_claimed_fix`, and `unknown_version` are **triage signals**, never automatic upgrade orders. Always check the official changelog for the installed commit and verify against installed C# source.
