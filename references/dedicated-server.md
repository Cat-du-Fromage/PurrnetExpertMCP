# PurrNet Host vs Dedicated Server — What to Check

References: PurrDocs `game-server-hosting/{README.md,edgegap.md,gameye.md}`, `systems-and-modules/host-migration/`, `services/backend/game-hosts.md`, and `edgegap-purrnet` (https://github.com/edgegap/llm-agent-skills/tree/main/skills/edgegap-purrnet). Do not copy Edgegap templates when not using Edgegap.

## Host != Dedicated (and Player-Hosted Continuity)

A **host** runs both server and local client; a **dedicated server** runs server-only (no local client). `OnSpawned(bool asServer)` runs twice on a host (once per role) and only once (`asServer == true`) on dedicated. `if (isHost)` guards usually break headless servers.

- **Critical anti-bug**: an `[ObserversRpc]` that initializes a world seed, manager, or server state runs on a host via its local client, but **never executes its body on a dedicated server**. Either use `[ObserversRpc(runLocally: true, bufferLast: true)]` (after verifying compatibility) or run server initialization directly in a plain server method and replicate to clients separately. Purely cosmetic RPCs do not need `runLocally: true`.
- **Player-hosted alternative (Host Migration)**: If the project does not require dedicated server anti-cheat/persistence and only wants sessions to survive the host leaving, consider **Host Migration** (`dev.purrnet.host-migration`, MIT/free, `v1.0.1` + `v1.1.0-preview.1`, requires **PurrNet `>= 1.27.0`**) over free production PurrRelay, UDP, or Steam P2P (`HostMigrationOrchestrator`, Cookie Scope `LiveWithProcess`/`StorePersistently`). Hidden/private/owner-only state must still be restored explicitly.

## Pre-build checks

1. Inspect `NetworkManager` **Start Server Flags** / **Start Client Flags** so server/client are not started twice; matchmade clients must not auto-connect to `127.0.0.1`.
2. Verify transport, protocol, and internal vs external ports. PurrNet UDP defaults to `5000` (Edgegap templates often use `7777`). PurrNet **`v1.27.0`** stripped built-in Edgegap auto-setup from `UDPTransport`/`WebTransport`; read `ARBITRIUM_PORTS_MAPPING` if configuring Edgegap ports dynamically, pass `private_username`/`private_token` for private registries, and account for Edgegap's **60-minute free-plan deployment timeout**.
3. For **Gameye** (`game-server-hosting/gameye.md`): build with `--platform linux/amd64`, pass `-logFile -` in `ENTRYPOINT`, push to Docker Hub or GHCR, use `api.sandbox-gameye.gameye.net` for trial tokens (`api.production-gameye.gameye.net` for enterprise), format `ttl` as a string (e.g. `"1h"`), exit with **exit code `0`** on clean shutdown, and handle HTTP **`409`** idempotency on session creation.
4. For **PurrBackend Game Hosts** (`services/backend/game-hosts.md`): launching Edgegap/Gameye servers directly from PurrNet lobbies/matchmaking via Cloud Code (*"My own servers"*) is Early Access on request via Discord.
5. Audit `[ObserversRpc]`, `isHost`, `Camera.main`, `AudioSource.Play`, `Input.*`, and UI across server code paths so headless execution never throws.
6. Confirm server-driven spawning and that all required scenes are in Build Settings.
7. Allow `NetworkManager.StartClient()` to transition asynchronously; do not abort because `clientState` is still `Disconnected` immediately after calling it.
8. Review Network Rules independently of deployment; a dedicated server does not automatically stop client-side abuse. Keep secrets/tokens out of client builds.

## End-to-end verification

1. A headless server build starts with no local client and logs the expected listening port.
2. Two separate client builds connect over the matching transport and external port.
3. Server-spawned world state exists and stays consistent on both clients.
4. Clients can play, disconnect, reconnect, and late-join with valid initial state.
5. Graceful shutdown (exit code `0`), timeouts, and transport error paths are verified.

Delegate Edgegap Docker/allocation/matchmaker/shutdown workflows to `edgegap-purrnet` when installed. Never treat validation on an external sample as proof for the user's project.
