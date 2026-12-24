# Workflow C — Host/Client to Dedicated Server

## Target deliverable

A **headless server process without a local client** starts cleanly, initializes its authoritative world, and runs game systems. Two REMOTE clients load the scene, play, and receive authoritative state mutations. A bare `Connected` log does not validate the workflow.

## Phase D0 — Audit the existing project

Run `python scripts/audit_dedicated_readiness.py <PROJECT> --json`, then manually verify every finding. Inspect all scenes and `NetworkManager`, Start Server/Client flags, transports (UDP/WebTransport/Composite), ports, and `Application.targetFrameRate` (note: PurrNet `v1.12.1+` sets `Application.targetFrameRate` to tick rate on server builds automatically — verify rather than assuming unset). Search for `isHost`, `StartHost`, `[ObserversRpc]`, `[TargetRpc]`, `runLocally`, `StartClient`, `clientState`, `OnSpawned(bool asServer)`, `Camera.main`, audio, `Input.*`, and client-only components. Check for scripts invoking `StartServer()` or `StartClient()` twice. Static checks alone never prove readiness.

## Phase D1 — Adapt without rewriting scenes

- **Preserve the Editor host + clone workflow** unless the user asks to replace it; avoid breaking local testing flags when adding dedicated support.
- Keep a single authoritative server bootstrapper; never start a local client inside the dedicated process.
- Any scoring, seed, spawn, or round logic gated on `isHost` must run under `isServer` without a local client.
- A standard `[ObserversRpc]` will not run its body on a headless dedicated server. If it initializes server state, split server initialization from client broadcast, or evaluate `runLocally: true` after checking exact installed signatures and semantics.
- Guard or strip camera, UI, audio, and Unity Input dependencies on the server without removing server-side physics or collision logic.
- Network configuration: bind the server to its internal interface/port and connect clients to the external address/port with matching transport protocols. **Do not copy Edgegap template ports** into a generic self-hosted project.
- `StartClient()` is asynchronous: do not treat an initial `Disconnected` state as an immediate connection failure.

## Phase D2 — Local validation

1. Compile a Linux Dedicated Server build (or target dedicated build) with all required scenes included in Build Settings.
2. Start the server alone; verify it logs its listening port and creates authoritative world state (timer/score/resources) before the first client connects.
3. Join with two clients (separate builds, not only Editor clones) using configurable address/port; verify world sync, scoring, and authoritative interactions.
4. Confirm unauthorized client actions are rejected and late joiners recover full replicated state.
5. Verify clean disconnect, server shutdown, timeouts, and logs (plus Bandwidth Profiler / `StatisticsManager` server FPS under load).

## Phase D3 — Cloud handoff

If deploying to Edgegap, **hand off to `edgegap-purrnet`** for Docker, SDK, plugin, credentials, cloud port mapping, and matchmaker setup, following `edgegap-handoff.md`. Do not assume an external sample proves the user project compiles. WebGL targets require a browser-compatible transport tested directly in browser builds.
