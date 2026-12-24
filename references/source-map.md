# PurrNet Source Map

> Last verified: **December 24, 2026**. Branches, packages, and docs evolve; always check the installed package first.

## 1. Official website, docs, and AI endpoints

- Docs index: https://purrnet.dev/docs (Markdown source: https://github.com/PurrNet/PurrDocs, TOC: `SUMMARY.md`)
- Machine-readable docs & MCP: https://purrnet.dev/llms.txt, https://purrnet.dev/llms-full.txt, official PurrNet MCP https://purrnet.dev/api/mcp
- Free Stuff Fridays (free production services & releases): https://purrnet.dev/free (`/free/relay`, `/free/purrvoice`, `/free/purrbackend`, `/free/host-migration`; 4 of 5 opened as of Dec 24, 2026; Present 5 opens Dec 25, 2026)
- Package catalog & install pages: https://purrnet.dev/packages, https://purrnet.dev/install
- Core doc entry points: [Installation](https://purrnet.dev/docs/getting-started/installation-setup), [Minimal Setup](https://purrnet.dev/docs/getting-started/getting-started), [Troubleshooting](https://purrnet.dev/docs/getting-started/troubleshooting), [Releases & Stability](https://purrnet.dev/docs/readme/releases-and-stability), [NetworkManager](https://purrnet.dev/docs/systems-and-modules/network-manager), [Host Migration](https://purrnet.dev/docs/systems-and-modules/host-migration), [PurrDiction](https://purrnet.dev/docs/client-side-prediction), [PurrVoice](https://purrnet.dev/docs/tools/purrvoice-voice-chat), [PurrNet Services / Backend](https://purrnet.dev/docs/services).

`SUMMARY.md` is a topic index, not proof that a page matches the project's installed version. Check version gates (`{% version %}`) on sensitive questions.

## 2. Official GitHub repositories & UPM URLs

Organization: https://github.com/orgs/PurrNet/repositories

- **PurrNet** (`dev.purrnet.purrnet`, MIT) — `https://github.com/PurrNet/PurrNet` (`release` = `v1.27.0`, `dev` = `v1.28.0-beta.10`). UPM: `https://github.com/PurrNet/PurrNet.git?path=/Assets/PurrNet#release` (or `#v1.27.0` pinned). Core runtime in `Assets/PurrNet/Runtime/`, examples in `Assets/PurrNet/Examples/`.
- **PurrDocs** — `https://github.com/PurrNet/PurrDocs` (`main`, 280 public doc pages + 105 admin-only `cheetah/` pages as of Dec 24, 2026).
- **PurrDiction** (`dev.purrnet.purrdiction`, MIT) — `https://github.com/PurrNet/PurrDiction` (`release` = `v1.6.0`, `dev` = `v1.7.0-beta.3`). UPM: `https://github.com/PurrNet/PurrDiction.git?path=/Assets/PurrDiction#release`.
- **HostMigration** (`dev.purrnet.host-migration`, MIT, free) — `https://github.com/PurrNet/HostMigration` (`v1.0.1`). UPM: `https://github.com/PurrNet/HostMigration.git?path=/Assets/Tool#v1.0.1`.
- **PurrServices** (`dev.purrnet.services`, MIT, free) — `https://github.com/PurrNet/PurrServices` (`v1.5.0` stable). UPM: `https://github.com/PurrNet/PurrServices.git?path=Assets/Tool#release`.
- **PurrBackend** (MIT, free hosted service) — `https://github.com/PurrNet/PurrBackend`.
- **PurrRelay** (MIT, free hosted service + self-hostable) — `https://github.com/PurrNet/PurrRelay`.
- **PurrVoice** (`dev.purrnet.voice`, MIT, free) — installed via **Tools -> PurrNet -> PurrNet Packages** or https://purrnet.dev/install/purrvoice (not publicly hosted on GitHub as of Dec 24, 2026).
- **PurrLobby** (`dev.purrnet.purrlobby`, MIT) — `https://github.com/PurrNet/PurrLobby` (requires `PurrUI`; legacy repo: `PurrNet/PurrNet-Lobby`).
- **PurrUI** (`dev.purrnet.ui`, MIT) — `https://github.com/PurrNet/PurrUI`, UPM: `https://github.com/PurrNet/PurrUI.git?path=Assets/PurrUI#release`.
- **EOS Transport** (`dev.purrnet.eostransport`, MIT) — `https://github.com/PurrNet/PurrNetEOSTransport`, UPM: `https://github.com/PurrNet/PurrNetEOSTransport.git?path=/Assets/EOSTransport#release`.
- **Facepunch** (`dev.purrnet.facepunch`, MIT) — `https://github.com/PurrNet/PurrNet-Facepunch`, UPM: `https://github.com/PurrNet/PurrNet-Facepunch.git?path=/Assets/PurrNetFacepunch#release`.
- **Conversion Tool** (`dev.purrnet.conversion`, MIT) — `https://github.com/PurrNet/PurrNet-Conversion-Tool`, UPM: `https://github.com/PurrNet/PurrNet-Conversion-Tool.git?path=/Assets/PurrNet-Conversion`.
- **Dissonance** (`dev.purrnet.dissonance`, MIT) — `https://github.com/PurrNet/PurrNet-Dissonance`.
- **Samples, binaries & benchmarks**: `PurrNet/PurrNet-Incremental-Sample`, `PurrNet/game-jam-template`, `PurrNet/PurrOpus`, `PurrNet/unity-netcode-benchmark`.
- **Membership / Studio packages** (see `https://purrnet.dev/packages`): `PurrSave` (`dev.purrnet.saving`, House Cat); `PurrPipes` (`dev.purrnet.purrpipes`), `PurrMonitor` (`dev.purrnet.monitor`), `Platform Orchestrator` (`dev.purrnet.platformorchestrator`), `Diagnostics` (`dev.purrnet.diagnostics`) (Studio).

## 3. Historical Discord / Stray Help archive

- Pinned immutable revision: `https://github.com/nmban/Purrnet-Stray_Help/tree/e6140a571228044fe670b500e245f6bb370b2e06` (`llms.txt`, `docs/FAQ.md`, `docs/QUICK_REFERENCE.md`, `docs/changelogs/versions.md`, `docs/dev-answers/*.md`).
- Claims ~15,000 Q&A messages up to v1.20.0; this is **dated testimony**, not current official documentation. Curated triage scenarios live in `references/historical/incident-catalog.json` (only a subset of the archive has been audited). Optional local search uses `scripts/sync_stray_archive.py` and `scripts/search_stray_archive.py`.
- Known contradictions with current PurrDocs: "latest" version (`1.20.0`), old `BlenMiner` URL, "no Dissonance integration", "PurrTransport dev-only", "PurrVoice paid Early Access", membership vs loaded-scene events, and old callback names. The project's installed source always takes precedence.

## 4. Targeted lookup workflow

1. Identify the exact symbol, package, or feature in the user's request.
2. Check installed C# source (`get_purrnet_api` / `find_api.py`) and package versions (`get_purrnet_project_context` / `inspect_project.py`).
3. Confirm behavior against synced PurrDocs (`search_purrnet_docs` / `docs_catalog.py` / `references/documentation-map.md`) and version gates (`check_purrnet_compatibility`).
4. For known bug symptoms only, check `references/historical/incident-catalog.json` via `scripts/historical_issues.py` as hypotheses.
5. For addons (`dev.purrnet.*`), always verify their separate package ID, version, and dependencies.
