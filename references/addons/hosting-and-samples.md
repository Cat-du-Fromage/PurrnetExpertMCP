# Hosting, deployment, and game examples

**Official docs**: `game-server-hosting/{README.md,edgegap.md,gameye.md}`, `systems-and-modules/transports/purr-transport.md`, `systems-and-modules/host-migration/*`, `services/backend/game-hosts.md`, `services/web-games.md`, `full-game-guides/`, `community-guides/`, `readme/performance/`.

- **Choose the right topology**:
  - **Player-hosted over free PurrRelay / Steam P2P / EOS P2P**: Zero server bill; PurrRelay (`PurrTransport`) is free in development and production for linked projects under fair use (and open-source MIT at `PurrNet/PurrRelay` for self-hosting). Add **Host Migration** (`dev.purrnet.host-migration`, MIT/free, `v1.0.1` + `v1.1.0-preview.1`, requires **PurrNet `>= 1.27.0`**) when sessions must survive the host leaving.
  - **Dedicated headless servers** (self-hosted, Edgegap, Gameye): Prefer server-authoritative dedicated hosting when cheating risk, persistent worlds, or competitive latency matter. Validate listening address, internal vs external port mapping, and firewall/NAT before matchmaking.
  - **PurrBackend Game Hosts** (`services/backend/game-hosts.md`): Defaults to player-hosted over PurrRelay; *"My own servers"* (launching Edgegap or Gameye dedicated servers from PurrNet lobbies/matchmaking via Cloud Code) is Early Access on request via Discord.
  - **Free Web games hosting** (`services/web-games.md`): Publish WebGL builds from Unity (**Tools -> PurrNet -> Publish Web Game**, requires `PurrServices` + Web Build Support) or via PurrNet's MCP to share a browser play link.
- **Edgegap & Gameye specifics**:
  - **Edgegap**: Handled by `edgegap-purrnet` when installed. PurrNet `v1.27.0` stripped built-in Edgegap auto-setup from `UDPTransport`/`WebTransport` (use Edgegap's Unity plugin and `ARBITRIUM_PORTS_MAPPING` for dynamic ports). Private container registries use `private_username` / `private_token`; note Edgegap's **60-minute free-plan deployment timeout** gotcha.
  - **Gameye** (`game-server-hosting/gameye.md`): Build `--platform linux/amd64`, pass `-logFile -` in `ENTRYPOINT`, push to Docker Hub or GHCR, use `api.sandbox-gameye.gameye.net` for trial tokens (`api.production-gameye.gameye.net` for enterprise), pass `ttl` as a duration string (e.g. `"1h"`), exit with **exit code `0`** on clean shutdown, and treat HTTP **`409`** as idempotent session creation.
- **Host vs dedicated patches**: Check `NetworkManager` auto-start flags, asynchronous `StartClient()`, and `[ObserversRpc(runLocally: true)]` for server-side initialization only after verifying the installed version and actual need.
- **Samples & historical advice**: GitHub samples (`PurrNet-Incremental-Sample`, `game-jam-template`) are intermediate references that may target `dev`, different Unity versions, or permissive Network Rules; sample compilation does not prove user-project compilation. Treat Stray Help answers as dated hypotheses.

Delivery: separate evidence by level — D1 docs, D2 installed API, D3 Unity compile, D4 two clients, D5 dedicated server, D6 loss/jitter. Report only levels actually achieved.
