# PurrBackend & PurrServices: End-to-End Production Workflow

Official: `services/{README.md,ai-assistants.md,web-games.md,data-sharing.md}` and `services/backend/{README.md,getting-started.md,sign-in/*,player-data.md,player-files.md,access-policy.md,game-servers.md,shared-data.md,project-data.md,stats-and-leaderboards.md,inventory.md,entities.md,friends.md,lobbies.md,game-hosts.md,matchmaking.md,payments/*,cloud-code/*,analytics.md,accounts.md,limits-and-errors.md}`.

## 1. Setup, scopes, keys, and build guards

- **Free in dev & production**: **PurrBackend** (`PurrNet/PurrBackend`, MIT) and **PurrServices** (`dev.purrnet.services`, MIT) are free under fair use with no player cap, subscription, or usage fees (hitting technical limits never bills).
- **Link & enable**: Install `PurrServices` via **Tools -> PurrNet -> PurrNet Packages** (or `https://github.com/PurrNet/PurrServices.git?path=Assets/Tool#release`), link your project in **Tools -> PurrNet -> PurrServices**, and enable **PurrNet Backend** on the dashboard (**Services** / formerly **Add-ons** -> **Enable backend**).
- **Scopes & profiles**: Keep Editor on `staging` (or `editor`) and **link the `Player Builds` profile before shipping** (unlinked builds hit shared test relay / fail backend calls).
- **Three keys, strict boundaries**: `pk_pub_...` (public client key, bounded by access policy); `sk_...` (**dedicated game servers only**, via env var/launch arg); `ak_...` (Editor/CI tooling only; `BackendAdminClient` is editor-only). `SecretKeyBuildGuard` and `FunctionsBuildGuard` block Unity builds if `sk_`/`ak_` keys or server-only functions leak into build files.

## 2. Unified static API & core workflows

Static properties on `PurrServices` (sharing `X-Player-Session` unless standalone): `.auth`, `.backendAuth`, `.isBackendStandalone`, `.data`, `.files`, `.projectData`, `.stats`, `.inventory`, `.entities`, `.friends`, `.lobbies`, `.lobbyCompatibility`, `.matchmaking`, `.purchases`, `.functions`, `.account`, `.seasons`, `.trades`, `.links`, `.players`, `.publisher`, `.activePlayerToken`, `.dataSharing` (plus `PurrDeviceSignIn`).

- **Sign-in & server verification**: 16 providers (Device/Username/Email-Password, Steam, Google, Microsoft, Twitch, Discord, Patreon, Apple, Game Center, Google Play Games, Meta Quest, Facebook, Epic, Battle.net, Custom OpenID, plus Game Server custom-ID auth). Call `CaptureSession()` to persist/capture session state cleanly; implement in-game account deletion (`accounts.md`) for store compliance. **Never send `X-Player-Session` to a game server** — mint a short-lived server ticket on the client via `GetServerTicketAsync` and verify it on the server with `VerifyTicketAsync` (moderate via `BanAsync`).
- **Data, files & Access Policy (`access-policy.md`)**: Default policy makes `server.*` client-read-only, `private.*` hidden (`not_found`), and other keys client-writable. **For authoritative games, set `default: "read"`**. Values replace whole (optimistic version); files cap at **5 MiB**. Use `shared-data.md` (studio-wide) and `project-data.md` (game-wide).
- **Stats, Inventory, Entities & Friends**: **Stats and Inventory catalogs are public** — never store hidden MMR or secrets in stats. Clients only write player-writable stats; game servers create stats on first write. Pass `ItemDefinition` to `PurchaseAsync` when buying catalog items.
- **Lobbies, Matchmaking & Game Hosts**: Use `CreateLobbyOptions.Default` (avoid bare `default(CreateLobbyOptions)` struct trap). `LobbyConnection` represents the player's live seat; distinguish `hostPlayerId` vs `ownerId`; use `activePlayerToken` where required. **Competitive matchmaking rejects device sign-in** (require platform/account sign-in). **Game Hosts** defaults to free **PurrRelay**; *"My own servers"* (Edgegap/Gameye via Cloud Code) is Early Access on request.
- **Cloud Code (`cloud-code/*`)**: C# (`[PurrFunction]`) or TS/JS (`defineFunction`), **Hosted by PurrNet** (Editor deploy) or self-hosted, plus **Scheduled** functions and event **Rules**. Called via typed clients or `PurrServices.functions.CallAsync(...)`; use `callers = FunctionCallers.Servers` for server-only functions. Free fair use: **1M calls/month** per project (2M/account).
- **Payments (`payments/*`)**: `PurrServices.purchases` (`GetOptionsAsync`, `CheckoutAsync`/`WaitForOrderAsync`, `PrepareStoreAsync`/`RedeemAsync`). Live today: Test store (non-prod), Stripe, Xsolla, Steam; Apple & Google Play coming soon.
- **Web Games, Data Sharing & Official MCP**: Publish browser builds via **Tools -> PurrNet -> Publish Web Game** (`services/web-games.md`); check `PurrServices.dataSharing` before telemetry (`services/data-sharing.md`); connect AI tools to `https://purrnet.dev/api/mcp` (`services/ai-assistants.md`, free for docs; scoped tokens for project/account ops).
- **PurrServices `v1.6.0-beta` additions**: `MatchmakingTicketWatch` / `WatchTicket`, `CheckNameAsync` / `RenamePlayerAsync`, `PurrTelemetry`, and `UnityIapStoreBuyer` (compiles when Unity IAP 5+ is installed).

## 3. Rate limits & anti-patterns

- **Concurrency & rate limits (`limits-and-errors.md`)**: **Max 2 concurrent requests/player** and **120 req/min/player**; tune `ServiceHttp.busyRetries` instead of tight retry loops.
- **WebGL**: Never use `Task.Delay` on WebGL (hangs the single-threaded runtime).
- Never leave `coins`/`xp`/`rank`/`unlocks` client-writable, embed `sk_`/`ak_` keys or session tokens in builds/logs, ship on `staging`/unlinked `Player Builds`, confirm Apple/Google IAP before `RedeemAsync`, or assume `function_timeout` did not execute (make mutations idempotent on `ctx.callId`).

Tests: verify in `staging` first; confirm `403 server_only` on tampered client writes, `SecretKeyBuildGuard` clean build, `GetServerTicketAsync`/`VerifyTicketAsync` flow, Cloud Code `callers` enforcement, and linked `Player Builds` profile.

