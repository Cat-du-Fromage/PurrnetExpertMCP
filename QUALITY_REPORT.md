# Quality & Delivery Report — PurrNet Expert

## Scope and Sources

- **2026-12-24 refresh**: Official documentation synced from `PurrNet/PurrDocs` `main` at commit `901e08bfbb29d53de125235260b475aebb697ac2` (**395 Markdown pages**, 394 indexed pages, 2,438 passages in SQLite FTS5 schema v2; 105 unlaunched `cheetah/` pages isolated under `product="cheetah"`). Covers PurrNet `v1.27.0` (`release`) / `v1.28.0-beta.10` (`dev`), PurrDiction `v1.6.0` (`release`) / `v1.7.0-beta.3` (`dev`), and free-tier ecosystem releases (PurrRelay production, PurrVoice MIT, PurrBackend/PurrServices, Host Migration).
- **Historical v0.9.0 baseline (2026-11-13)**: Initial pack audited against `PurrDocs` commit `5b146a3bd382ffda7d214af912b106d131301c0c` (217 Markdown pages) and Anthropic Agent Skill best practices.
- **Evidence precedence for generated code**: Installed Unity package C# source > version-matched official source > compatible official docs > illustrative examples > dated community Discord notes.

## Key Improvements (v0.9.0 -> Dec 2026 Refresh)

| Area | Earlier gap | Remediation |
| --- | --- | --- |
| Residual `Library/PackageCache` | Stale cache without manifest/lock activation could be treated as installed | `project.py`, `check_doc_versions.py`, `find_api.py`, and `inspect_project.py` require manifest/lock activation for cache candidates |
| Unity 6 Git cache resolution | `resolved_git_cache()` only matched pinned `#<sha>` locators | Supports Unity 6 content-addressed caches via `projectResolution.json` for branch/tag locators while marking commit provenance unverified |
| C# declaration lookup | `get_purrnet_api` missed constructors, fields, constants, enum members, and long properties | `api_lookup.py` parses constructors, fields/constants, enum members, and compact property accessor summaries |
| Search & Cheetah isolation | Pure `OR` fallback, no stemming, marketing/Cheetah pollution | FTS5 `porter` tokenizer, `AND` + bilingual FR/EN expansion, technical-first tier ordering, `cheetah/` isolated to `product="cheetah"` |
| Routing & coverage | Unrouted Mirror/FishNet migration, Host Migration, Reconnection, Sync decision, `SyncArray`/`SyncQueue`, Bots, PurrBackend/PurrServices, PurrLobby Nakama, Web Games, Client-Only Builds, `NetworkLOD`, Floating Origin, `PredictedRigidbody`/`PredictedTransform`/`PredictedViewAttachment`, pooling, playtesting, troubleshooting | Expanded `references/task-routes.json` (218 routed PurrDocs pages, 0 critical unrouted; removed empty stub pages) and updated `doc_coverage_matrix.py` (`services/` tech, `cheetah/` prelaunch) |
| Static replay & readiness guards | `guard_predicted_code.py` missed `PredictedStateNode`/`StateSimulate` and expression-bodied helpers; `roslyn/Program.cs` missed property accesses (`Time.deltaTime`) and `new Random()`; `audit_dedicated_readiness.py` mishandled URL strings and `runLocally: false` | Fixed across Python and Roslyn guards with regression tests |
| Live UPM package IDs | `project.py`, `find_api.py`, `inspect_project.py` used outdated `purrvoice`/`purrservices`/`purrui` IDs | Updated to verified live IDs (`dev.purrnet.voice`, `dev.purrnet.services`, `dev.purrnet.ui`, `dev.purrnet.host-migration`, etc.) |

## Observed Automated Validation

| Check | Result |
| --- | --- |
| MCP unit & stdio tests (`tests/test_mcp.py`) | **22/22 passing** |
| Skill regression tests (`scripts/test*.py`) | **111/111 passing** |
| Pack & authoring validators (`validate_skill.py`, `audit_doc_links.py`, `audit_skill_authoring.py`) | Passing (0 errors) |
| PurrDocs coverage (`docs_catalog.py coverage`, `doc_coverage_matrix.py --fail-missing-routed --fail-unrouted-critical`) | Passing (395 pages, 218 routed, 105 Cheetah isolated, 0 missing/critical unrouted) |

### Not Executed in This Environment (No Inference Allowed)

- Unity Editor C# compilation of illustrative assets or user projects: **not run**.
- Live host + remote client, headless Linux dedicated server, rollback, and stress network tests: **not run**.
- Spontaneous LLM activation rates on Claude/Codex sessions: **not measured** (use `evals/V09_REAL_AGENT_PLAN.md` and `evals/MCP_COMPARATIVE_PLAN.md`).
- Optional Roslyn C# tool build/execution (`dotnet` not required in Python CI): **not run**.

## Reproduction Commands

```sh
uv run --no-sync python -X utf8 -m unittest discover -s tests -v
uv run --no-sync python -X utf8 -m unittest discover -s scripts -p "test*.py" -v
uv run --no-sync python -X utf8 scripts/validate_skill.py
uv run --no-sync python -X utf8 scripts/audit_skill_authoring.py
uv run --no-sync python -X utf8 scripts/docs_catalog.py coverage
uv run --no-sync python -X utf8 scripts/doc_coverage_matrix.py --fail-missing-routed --fail-unrouted-critical
uv run --no-sync purrnet-expert-cache status --verify
```
