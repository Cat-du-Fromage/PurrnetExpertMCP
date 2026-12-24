# Workflow B — Fix a Bug Without Assigning Cause Prematurely

## 0. Collect evidence

Gather without repetition: exact symptom, host/dedicated/client role, resolved PurrNet and PurrDiction versions/commits, OS/build vs Editor, transport, minimal reproduction, separate `server.log` and `Player.log`, and `Packages/packages-lock.json`. Record expected vs observed behavior and player count.

## 1. Controlled reproduction

Run the matrix: Editor host (server + local client), remote client, dedicated server (no local client), and late-joining client; compare logs. Present any plausible fix without a reproduced scenario as an unverified hypothesis.

## 2. Symptom decision tree

| Symptom | First checks, then docs |
|---|---|
| Missing RPC | spawn state, ownership, observers, connection state, channel, and host/client role; `core/messaging-and-mtu.md` |
| Duplicate RPC | `OnSpawned(bool asServer)` dual host call, repeated subscriptions, `runLocally`, server + client invocation |
| Empty world on dedicated | `isHost` gates, client-only `ObserversRpc` initializing server state, server spawn path, Build Settings scenes |
| Instant connect loop | `StartClient` is async; transient `Disconnected` state, `NetworkManager` auto-start flags (MPPM roles do not drive PurrNet), port |
| Transform jitter | check `StatisticsManager` **server FPS** first, then competing writers, ownership, interpolation buffer, Rigidbody sync, transport, RTT |
| Empty state on late join | `SyncVar`/`SyncList` initial state, observers, `onPlayerLoadedScene`, DDOL rule (`AlwaysIncludeDontDestroyOnLoadScene`), pooling, late subscriptions |
| Serialization / IL2CPP build | `.asmdef`, code stripping, `Tools -> PurrNet -> Features -> Debug -> Enable Delta Validator` (`PURR_DELTA_CHECK`), `Type Hash Resolver`, installed versions, exact compiler log |
| Predicted correction | unrestored `STATE`, external input inside `Simulate`, raw `Instantiate` instead of `hierarchy.Create`, non-idempotent effect, policy, PurrDiction version |

See `references/tools/troubleshooting-playbook.md`, `references/tools/diagnostics.md`, `references/dedicated-server.md`, and `references/historical/triage-playbook.md`.

## 3. History is a lead, not a diagnosis

Run `python scripts/historical_issues.py "<SYMPTOM>" --project <PROJECT> --json`. Compare the archived fix milestone against the installed package version and current source. A bug "fixed in v1.2.1" **does not explain** the same symptom on v1.27.0 without regression evidence.

## 4. Isolate and fix root cause

State a testable cause (e.g. `"Server state is uninitialized before the RPC fires"`), not `"PurrNet bug"`. Keep the patch minimal. Do not sprinkle `runLocally: true` on every RPC indiscriminately; often an explicit server logic call plus a client-only RPC is clearer. Avoid swapping transports or dependencies when logs point to a double subscription or server FPS drop.

## 5. Regression verification

Re-run the BEFORE scenario on host + dedicated (if applicable), two clients, late join, simulated packet loss, and target build. If runtime execution is unavailable, provide the exact reproduction script and log instrumentation. Report observed vs unobserved gates per `references/validation/acceptance.md`.
