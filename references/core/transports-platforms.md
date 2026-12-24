# Transports: choosing across platforms

Official: `systems-and-modules/transports/{README.md,udp-transport.md,web-transport.md,composite-transport.md,steam-transport.md,eos-transport.md,local-transport.md,purr-transport.md,simulating-latency.md}`.

| Requirement | Primary option | Important constraints |
| --- | --- | --- |
| Direct LAN / desktop / dedicated | `UDPTransport` | Match IP, port, bind (`0.0.0.0`), firewall, NAT, protocol. Supports host migration. **`v1.27.0+` (`b2534649`)**: Edgegap auto-setup was unhooked from `UDPTransport` (files remain in `Addons/Edgegap` unused); configure ports explicitly. |
| Browser / WebGL | `WebTransport` (WebSocket) | Browsers cannot open raw UDP; check WS/WSS, TLS, reverse proxy. **`v1.27.0+`**: Edgegap auto-setup unhooked from `WebTransport`. |
| Relay + optional P2P (PC/web/mobile/console) | `PurrTransport` | **PurrRelay is free in dev & production** under fair use for linked projects (link **Player Builds** profile via `PurrServices`; unlinked uses shared test relay) and MIT self-hostable (`PurrNet/PurrRelay`). Probe regions with **`PurrTransportUtils.PingRelayAsync` / `MeasureRelayServersAsync`** (no `PurrTransport.Ping()`). Supports WebRTC/NAT P2P, Local Discovery (`v1.27.0+`), `HostLoopback` (`v1.28`), host migration, and Consensus preview (up to 64 players on `v1.28`). |
| Steam ecosystem (desktop) | `SteamTransport` | Supports **either `Steamworks.NET` OR `Facepunch.Steamworks`** (`dev.purrnet.facepunch` / `PurrNet-Facepunch` bundles Facepunch 2.5.2 + native libs, `v1.26.0+`). Installing both triggers a compile `#error`. Supports Steam P2P host migration (`supportsPeerHostMigration`). For local dev testing without your own App ID, place `steam_appid.txt` containing `480` in the project root. Desktop-only. |
| Unity Transport / UGS Relay | `UTPTransport` | Built-in addon (`Addons/UTP`); integrates with Unity Transport / UGS Relay (`v1.26.0+` times out failed connects after 5 s). |
| Nakama realtime backend | `NakamaTransport` | Built-in addon (`Addons/Nakama`); uses Nakama matches (WebSocket relay). |
| Epic Online Services | `EOSTransport` | Official MIT addon (`dev.purrnet.eostransport` / `PurrNetEOSTransport`); depends on PlayEveryWare `com.playeveryware.eos`, remote Product User ID, matching `socketName`; watch focus-server-window quirk in local dual-window tests. |
| Multi-platform simultaneous transports | `CompositeTransport` | Client picks first supported transport; server starts all supported layers; map ports per layer. **Unsupported by Host Migration.** |
| In-process single-editor tests | `LocalTransport` | No socket; **must start both server and client (`StartHost`)** or networked objects (incl. `PredictionManager`) will not spawn. |

Before building: verify client/server transport match, ports, TLS, `StartFlags`, and defines (`SIMULATE_NETWORK` is required for `NetworkSimulation` in builds, with per-direction latency; check `StatisticsManager.hasPingEstimate >= 1.23.0`). For Edgegap deployment specifics, delegate to `edgegap-purrnet`.
