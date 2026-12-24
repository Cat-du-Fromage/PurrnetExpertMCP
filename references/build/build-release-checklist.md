# Multiplayer build and release: proof checklist

**Sources**: [Code Stripping](https://purrnet.dev/docs/systems-and-modules/code-stripping), [Network Manager](https://purrnet.dev/docs/systems-and-modules/network-manager), [Transports](https://purrnet.dev/docs/systems-and-modules/transports), [Bandwidth Profiler](https://purrnet.dev/docs/systems-and-modules/bandwidth-profiler).

## Before compilation

- Pin actual versions and revisions: `Packages/manifest.json`, `packages-lock.json`, embedded/PackageCache packages, `.asmdef` files, and scripting define symbols.
- List client/server scenes, prefabs, `NetworkAssets`, Addressables catalog, and external provider versions.
- Set `StartServer` / `StartClient` `StartFlags` for `Editor`, `Clone`, `ClientBuild`, and `ServerBuild`; avoid accidental double boot.
- Choose `NetworkRules` (`ServerStrict` or custom rules for anti-cheat), authentication, handshake/version mismatch policy, cookies/reconnection, and visibility.
- Configure Project Settings → Multiplayer → PurrNet:
  - **Strip Code Mode** (off by default: `DoNotStrip`; `[ServerOnly]` / `[ServerRpc(stripCode: ...)]` can strip server logic in client builds, but **is not proof of server security** — inspect the emitted assembly).
  - **Client Only Builds** (`PURRNET_CLIENT_ONLY_BUILDS` + `[StripInClientOnlyBuild]`, `v1.26.0+`) for dedicated-server-only games (disables client hosting / host migration).
  - **Guard Failure Action** (`GuardFailureAction`) if using `[Server]` / `[Owner]` / `[Client]` guards.

## Build validation

1. Editor compiles without blocking warnings or IL post-processor errors.
2. Build the target **client** (Windows/Linux/macOS/WebGL/mobile/console) with IL2CPP when targeted.
3. Build **Linux Dedicated Server** if applicable.
4. Inspect assembly references, stripping, `link.xml`, serializers, AOT, Addressables, and Mono/IL2CPP output. On IL2CPP assembly load failures, use **Tools → PurrNet → Features → Debug → Diagnose IL2CPP Assembly Load Failure (post failed IL Build)**.
5. Verify startup logs: network listening on expected transport/port, no unintended `127.0.0.1` self-connection.

## End-to-end tests

- 2 real clients + dedicated server (or host + host migration): auth/denial, late join, scene transitions, disconnect/reconnect with cookies, `ClientDisconnectInfo.wasKicked`, ownership/visibility, sync types late join.
- Latency/packet loss/MTU, CPU/bandwidth profiling (Bandwidth Profiler & DeltaPacker Analysis), target player count load.
- Inspect the shipped client build: no server tokens, backend secrets, or unnecessary server-only data.
- Never claim "compiled/tested" without Unity logs/artifacts and reproducible steps.
