# Functional depth audit and residual limitations

**This is not official documentation.** Upstream sources: https://purrnet.dev/docs, https://purrnet.dev/free, and https://github.com/PurrNet/PurrDocs (snapshot audited Dec 24, 2026). Always distinguish between (a) a page present in the local PurrDocs clone, (b) a mandatory route that loads it, (c) an illustrative snippet, and (d) code compiled and tested in Unity.

| PurrDocs family | Status | Reading guides | Evidence limitations |
|---|---|---|---|
| NetworkManager, auth, sessions, reconnect & Bots | Functional guides | `core/network-manager`, `authentication`, `connection-lifecycle`, `reconnection-and-late-join`, `tools/diagnostics` | Auth, reconnect, and bot tests in Unity not executed here |
| Ownership, Network Rules, Visibility | Guides + scenarios | `core/ownership-and-rules`, `network-visibility`, `visibility-advanced`, `visibility-priority` | No multi-observer Unity fixtures compiled |
| RPC, Broadcast, Channels | Guide + recipes | `core/rpc-and-broadcasts`, `rpc-advanced`, `messaging-and-mtu` | Codegen/MTU must be measured per installed package |
| Sync Types / Modules | Guide + snippets | `core/sync-types`, `sync-recipes`, `sync-types-decision` | Illustrative snippets only |
| Transports & platforms (incl. free PurrRelay, Facepunch, EOS) | Guides | `core/transports*`, `addons/hosting-and-samples` | Steam/EOS/WebGL/PurrRelay not live-tested here |
| Host Migration (MIT/free, `dev.purrnet.host-migration`) | Dedicated core guide + routed docs | `core/host-migration`, `addons/lobby-voice-and-integrations`, `addons/hosting-and-samples`, `dedicated-server` | Multi-client host-loss/handoff not executed in Unity |
| PurrNet Services & PurrBackend (free in prod, Web games, MCP) | End-to-end workflow guide + routed docs (54 pages) | `addons/purrbackend-services-workflow`, `addons/lobby-voice-and-integrations`, `addons/purrlobby-workflow`, `addons/hosting-and-samples` | Live PurrServices/cloud-code calls not executed here |
| Spawning, scenes, registries, Addressables | Guide + playbooks | `core/spawning-and-scenes`, `scene-playbook`, `network-assets-addressables` | No Unity validation scene compiled |
| Plug n' Play components | 7 guides + selector | `components/*` | Rare components (e.g. `NetworkBones`) mostly indexed; no benchmark |
| Serialization / profiling | Guides + playbook | `core/serialization*`, `tools/diagnostics` | No IL2CPP/BitPacker build validation |
| PurrDiction INPUT/STATE, rollback, view, scenes | Best Practices, guides & recipes | `prediction/*` | No full predicted controller compiled |
| Prediction physics, hierarchy, modules, policies, view attachment | Targeted guides & recipes | `prediction/*` | No live jitter/latency simulation |
| Tools & addons (PurrVoice MIT/free, PurrLobby, Conversion Tool, Dissonance) | Synthetic guides | `addons/*`, `tools/*`, `build/*` | Verify installed package IDs and versions; Studio/House Cat packages are gated |
| Full game guides, Community guides, Made with PurrNet | Searchable in clone | `references/cache/official-docs` | Reference examples only, not normative API specs |
| Cheetah (multi-engine, admin-only in PurrDocs GitHub) | Excluded from default Unity PurrNet queries | — | Unlaunched as of Dec 24, 2026; not shown on public sitemap |

## Priority for new tasks

1. Identify the official PurrDocs section matching the request; **do not pick a recipe by habit**.
2. Read the local guide **and** the routed/versioned official pages, then check adjacent dependencies.
3. If a feature is only searchable in the clone, read the official page and consider adding a route rather than ignoring it.
4. Verify exact signatures in the installed Unity package (`get_purrnet_api` / `find_api.py`); never present skill snippets as compiled proof.
5. Run `python scripts/doc_coverage_matrix.py` on the refreshed clone and prioritize `technical-searchable-not-mandatory` pages relevant to user tasks.

## Structural limitations

Automatic skill triggering depends on the host agent and its skill catalog. The `description` frontmatter, project instructions, and `trigger_probe.py` are **locally testable proxies**, not guarantees of spontaneous invocation. Real-agent activation tests remain to be run (see `evals/AGENT_ACTIVATION_TEST_PLAN.md`).
