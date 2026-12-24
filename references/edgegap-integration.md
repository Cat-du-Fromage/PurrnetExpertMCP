# Cooperation with the `edgegap-purrnet` skill

Source: https://github.com/edgegap/llm-agent-skills/tree/main/skills/edgegap-purrnet and PurrDocs `game-server-hosting/edgegap.md` / `services/backend/game-hosts.md`.

`purrnet-expert` owns gameplay C#, RPCs, sync modules, authority, host-vs-dedicated bugs, serialization, PurrDiction prediction, version checks, and debugging.

`edgegap-purrnet` (if installed) takes over for Linux dedicated server deployment, standalone bootstrap, Edgegap Unity plugin / Docker builds, Edgegap deployments, Edgegap matchmaking, connection panels, cloud port mapping, and server lifecycle/shutdown. Do not force Edgegap on a self-hosted server, player-hosted PurrRelay, or Gameye project.

## Important PurrNet v1.27.0+ changes

- **No built-in Edgegap auto-setup in PurrNet**: PurrNet **`v1.27.0`** stripped Edgegap auto-setup code from `UDPTransport`, `WebTransport`, `PurrNet.Runtime.asmdef`, `PurrNet.Editor.asmdef`, and `InstallCompatiblePackages.cs`. Live `game-server-hosting/edgegap.md` confirms PurrNet has no built-in Edgegap integration; install Edgegap's own Unity plugin (`com.edgegap.unity-servers-plugin`) and configure the transport as a standard dedicated server.
- **Dynamic ports**: Edgegap maps a random external port to your container's internal port (e.g. UDP `5000` or `7777`) and injects `ARBITRIUM_PORTS_MAPPING` as an environment variable if you want to read the port dynamically before starting the transport.
- **PurrBackend Game Hosts (Early Access)**: `services/backend/game-hosts.md` documents starting Edgegap (or Gameye) dedicated servers directly from PurrNet Lobbies & Matchmaking via a Cloud Code function (*"My own servers"* is Early Access on request via Discord; default Game Host is a player hosting over free PurrRelay).

## Collaboration flow & operational handoff

1. `purrnet-expert` inspects Unity/PurrNet versions and gameplay logic, noting any host-only assumptions that break headless execution.
2. Load `references/workflows/edgegap-handoff.md` and hand off deployment to `edgegap-purrnet` when available, passing: `Unity version`, `PurrNet version/commit`, `NetworkManager/scene`, `start flags`, `transport/port`, `host-only callbacks`, `build evidence`, and `risks`.
3. `edgegap-purrnet` manages local dedicated -> Docker -> direct deploy -> matchmaker -> two real clients -> auto-stop and billing cleanup.
4. `purrnet-expert` re-checks gameplay changes, authority boundaries, and world state without a local client. Never commit Edgegap secrets into client or versioned project files, and never treat Edgegap sample validation as proof for the user's project.

Detailed comparison and review notes: `references/edgegap-comparison.md`.
