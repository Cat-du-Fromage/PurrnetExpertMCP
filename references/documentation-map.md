# Routing Map for All of PurrDocs

**Source of discovery**: complete repository `https://github.com/PurrNet/PurrDocs` and `SUMMARY.md`; local copy `references/cache/official-docs/`. During the audit on **2026-12-24** (`901e08bfbb29d53de125235260b475aebb697ac2`), the public `purrnet.dev/docs` tree contains **280 public pages** (and `PurrDocs` GitHub holds 395 `.md` files total, including 105 unlaunched admin-only `cheetah/` pages excluded from default Unity PurrNet queries). The synchronization script **does not filter** pages, and search covers files omitted from `SUMMARY.md`. This table gives starting paths, not an exhaustive page list.

## Routing by need

| Need | Starting pages in the PurrDocs clone | Other pages to discover |
| --- | --- | --- |
| Installation, versions, troubleshooting, migration | `getting-started/installation-setup.md`, `getting-started/getting-started.md`, `getting-started/troubleshooting.md`, `getting-started/converting-to-purrnet/` | `readme/releases-and-stability.md`, `readme/compatibility.md`, `api-documentation.md`, `tools/conversion-tool/` |
| Authority, rules, ownership | `systems-and-modules/network-manager/network-rules.md`, `systems-and-modules/network-identity/ownership.md` | `terminology/`, `network-visibility/`, `client-spawning-validation.md` |
| NetworkManager, players, bots, reconnect | `systems-and-modules/network-manager/README.md`, `network-manager/connection-and-player-events.md`, `network-identity/playeridentity.md`, `systems-and-modules/bots.md` | `network-manager/authentication.md`, scene module, network assets |
| Host Migration (MIT/free) | `systems-and-modules/host-migration/README.md`, `getting-started.md` | `graceful-handoff.md`, `transport-adapters.md`, `events-and-state.md` |
| Spawn, pooling, scenes, Addressables | `systems-and-modules/network-identity/spawning-and-despawning/README.md`, `systems-and-modules/network-identity/pooling.md`, `systems-and-modules/scene-module.md` | `systems-and-modules/addressables/`, `network-manager/scene-scoped-prefabs-and-assets.md` |
| Network Modules & Sync Types | `systems-and-modules/network-modules/common-pitfalls.md`, `systems-and-modules/network-modules/sync-types/` | `owner-only.md`, `syncbigdata/`, networking-custom-classes |
| RPCs & Broadcasts | `systems-and-modules/remote-procedure-call-rpc/README.md`, `systems-and-modules/broadcast.md` | `static-rpc.md`, `generic-rpc.md`, `awaitable-rpc.md`, `fully-local-rpc.md`, `pre-post-processors.md` |
| Serialization & performance | `systems-and-modules/bitpacker-serialization/`, `systems-and-modules/bandwidth-profiler.md`, `systems-and-modules/code-stripping.md` | `readme/performance/`, `network-transform.md` (position transforms / floating origin), scene assets |
| Transports, relay & hosting | `systems-and-modules/transports/README.md`, `purr-transport.md` (free production PurrRelay), `steam-transport.md`, `eos-transport.md` | `game-server-hosting/{edgegap.md,gameye.md}`, `systems-and-modules/transports/simulating-latency.md`, `systems-and-modules/collider-rollback.md` |
| PurrNet Services & PurrBackend (free in prod) | `services/README.md`, `services/backend/README.md`, `services/backend/getting-started.md` | `sign-in/*`, `player-data.md`, `player-files.md`, `stats-and-leaderboards.md`, `inventory.md`, `entities.md`, `friends.md`, `lobbies.md`, `game-hosts.md`, `matchmaking.md`, `payments/*`, `cloud-code/*`, `analytics.md`, `accounts.md`, `limits-and-errors.md` |
| Web games hosting & PurrNet MCP | `services/web-games.md`, `services/ai-assistants.md`, `services/data-sharing.md` | `services/backend/ai-assistants.md` |
| Plug n' Play components | `plug-n-play-components/` | Network Transform/Animator/Physics/Bones/Audio, state machine, adaptive sync |
| PurrDiction — fundamentals | `client-side-prediction/overview.md`, `client-side-prediction/predicted-identities.md`, `client-side-prediction/installation.md`, `client-side-prediction/scenes.md` | `client-side-prediction/README.md` |
| PurrDiction — Best Practices | **`client-side-prediction/best-practices.md`** | **`input-handling.md`, `state-handling.md`, `flow.md`, `security.md`** |
| PurrDiction — Policies, view, rollback | `client-side-prediction/prediction-policies.md`, `client-side-prediction/views-and-interpolation.md` | `predicted-physics-callbacks.md`, `built-in-components/predicted-view-attachment.md` |
| PurrDiction — Objects & pooling | `client-side-prediction/predicted-hierarchy.md`, `client-side-prediction/predicted-object-references.md`, `client-side-prediction/disposable-collections.md` | `built-in-components/`, `predicted-visibility.md`, `predicted-parent.md` |
| PurrDiction — Modules | `client-side-prediction/predicted-modules/README.md` | `predicted-timer-module.md`, `predicted-state-machine/` |
| PurrDiction — Security & Combat | `client-side-prediction/security.md`, `client-side-prediction/lag-compensation.md` | `deterministic-identity.md`, `multi-identity-interactions.md` |
| Addons: PurrVoice (MIT/free, 19 pages), PurrLobby, UI | `tools/purrvoice-voice-chat/{README.md,getting-started.md,voice-player.md,quality-and-bandwidth.md,debugging.md}`, `tools/purrlobby/`, `addons/`, `integrations/` | `providers/{input-providers,output-providers}/*` (Native/FMOD/Wwise/Multi-AudioSource), installed addon packages |
| Real examples | `full-game-guides/`, `community-guides/` | `PurrNet-Incremental-Sample`, `PurrDiction` tests |

## Blocking pages for PurrDiction & Core coverage

`docs_catalog.py coverage` requires at least the following pages when a local clone is present:

`client-side-prediction/best-practices.md`, `input-handling.md`, `state-handling.md`, `security.md`, `flow.md`, `prediction-policies.md`, `views-and-interpolation.md`, `predicted-hierarchy.md`, `predicted-object-references.md`, `disposable-collections.md`, `deterministic-identity.md`, `predicted-modules/README.md`, `built-in-components/predicted-identity-spawner.md`, `built-in-components/predicted-physics-callbacks.md`, `lag-compensation.md`, plus `systems-and-modules/network-modules/common-pitfalls.md`, `systems-and-modules/network-manager/network-rules.md`, `systems-and-modules/network-modules/sync-types/syncvar.md`, `systems-and-modules/remote-procedure-call-rpc/README.md`, `systems-and-modules/network-identity/spawning-and-despawning/README.md`.

**Procedure for unlisted features**: run `search_purrnet_docs` or `docs_catalog.py search <feature>` and read the relevant pages from the local clone; never assume a topic is undocumented just because this map omits it. Read only pages relevant to the task rather than bulk-loading the whole clone.

## Coverage matrix check

After `sync_sources.py`, run `python scripts/doc_coverage_matrix.py --fail-missing-routed --fail-unrouted-critical`. It inventories every Markdown page in the clone, surfaces unrouted technical pages, and blocks if a critical page lacks a mandatory route. Unlaunched `cheetah/` pages are classified separately from Unity PurrNet core docs.

Reinforced references: [client spawn validation & DDOL](core/spawn-security-and-persistence.md), [PlayerIdentity / SyncLazyRef](core/player-identity-and-lazy-refs.md), [host migration](core/host-migration.md), [reconnection & late join](core/reconnection-and-late-join.md), [PurrBackend & PurrServices](addons/purrbackend-services-workflow.md), [visibility priority](core/visibility-priority.md), [ColliderRollback](core/collider-rollback-classic.md), [predicted mirroring](prediction/mirror-and-visibility.md), [one-shot input](prediction/one-shot-input-and-events.md).
