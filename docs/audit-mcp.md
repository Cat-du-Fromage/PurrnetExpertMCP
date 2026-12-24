# PurrNet Expert MCP Audit

Initial audit conducted on 2026-11-13 (three GPT-6.1 Terra medium reviews) and updated on 2026-12-24 after remediation and PurrDocs cache refresh (`901e08bfbb29d53de125235260b475aebb697ac2`). [PurrNet Docs](https://purrnet.dev/docs) · [PurrNet Source](https://github.com/PurrNet/PurrNet) · [PurrDiction Source](https://github.com/PurrNet/PurrDiction).

## Coverage Summary

The local cache at `901e08bfbb29d53de125235260b475aebb697ac2` contains **395 Markdown files** (**394 indexed pages**, **2,438 passages**, schema v2): PurrNet core & Services/Host Migration/PurrVoice docs, PurrDiction docs, and 105 unlaunched `cheetah/` pages tagged `product="cheetah"` and excluded from default Unity queries.

| Scope | Status | Notes |
| --- | --- | --- |
| Classic PurrNet & Services | Routes expanded to 218 official pages, including Host Migration, Reconnection/Late Join, Sync Decision Matrix, `SyncArray`/`SyncQueue`, Bots, PurrBackend/PurrServices (incl. all 16 sign-in & 6 payment providers + data sharing), PurrLobby (incl. Nakama), Web Games, Mirror/FishNet conversion, Client-Only Builds, `NetworkLOD`, Floating Origin, PurrVoice, RPC subtypes, pooling, playtesting, and troubleshooting. | Unity runtime fixtures for transports, scenes, and multi-observer topologies remain external to this repo. |
| PurrDiction | Routes now cover `PredictedRigidbody`, `PredictedTransform`, `PredictedViewAttachment`, `scenes.md`, and mirroring version gates. | Some prediction-policy passages lack explicit upstream version gates; local C# source remains authoritative. |
| Natural-language search | Added FTS5 `porter` stemming, `AND`/comparison query tiers, expanded FR/EN stop words & bilingual synonyms, camelCase/symbol alias fallback, and technical-first ranking (demoting marketing/legacy/unrequested conversion pages). | Audited French queries, `"SyncVar vs RPC vs Broadcast"`, `"reconnexion joueur après déconnexion"`, and `"IsAwaitingMigrationRejoin"` all return relevant official docs in the top 5 results. |

## Reproduced Stdio Defects & Remediation Status

1. **HIGH — Residual `Library/PackageCache` entry treated as an active install** — **FIXED (2026-12-24).**
   - [project.py](../src/purrnet_expert_mcp/project.py) now requires manifest or lockfile activation before trusting `Library/PackageCache` candidates, emitting a warning and returning `version=None` / `unknown` compatibility when only a residual cache exists. Verified in `tests/test_mcp.py::test_residual_package_cache_without_activation_is_ignored` (and matched in `scripts/check_doc_versions.py`, `scripts/find_api.py`, and `scripts/inspect_project.py`).
   - Also extended `resolved_git_cache()` in [project.py](../src/purrnet_expert_mcp/project.py) to support Unity 6 content-addressed Git caches for branch/tag locators (e.g. `#release`) via `Library/PackageManager/projectResolution.json`, while keeping `active_source_revision=None` when commit provenance is unverified.
2. **HIGH — `get_purrnet_api` reported existing C# members as `not_found`** — **FIXED (2026-12-24).**
   - [api_lookup.py](../src/purrnet_expert_mcp/api_lookup.py) now extracts `constructor_declaration`, `field_declaration` (including `const`), and `enum_member_declaration`, descends into `enum_member_declaration_list`, and produces compact `{ get; private set; }` signatures for properties with large accessor bodies. Verified in `tests/test_mcp.py::test_constructors_fields_constants_enums_and_long_properties`.

## Spontaneous Activation & Tool Selection

`trigger_probe.py` and stdio tests verify deterministic routing rules and MCP protocol behavior, not spontaneous LLM tool selection. Skill installation (`scripts/install_project.py`) and MCP server registration remain separate steps; `install_project.py` now points explicitly to [installation.md](installation.md) and [claude.mcp.example.json](claude.mcp.example.json).

### Proposed Live Benchmark Experiment

Extend [MCP_COMPARATIVE_PLAN.md](../evals/MCP_COMPARATIVE_PLAN.md) with combined skill + MCP variants (with and without `AGENTS.md`/`CLAUDE.md` blocks) compared against baseline project-only and skill-only runs across fresh sessions, clients, and models. Measure:

| Metric | Trace event |
| --- | --- |
| Activation | Skill read and first MCP call before editing C# on networking tasks. |
| Ordering & relevance | Project context first, docs for behavior, API lookup for signatures, compatibility check for gated passages. |
| Grounding | Final decision matches returned version and reference provenance. |
| False positives | PurrNet calls on offline Unity or non-PurrNet tasks without migration intent. |

Target at least 90% relevant pre-edit calls and at most 5% out-of-scope calls, reporting denominators and confidence intervals per client and task family.
