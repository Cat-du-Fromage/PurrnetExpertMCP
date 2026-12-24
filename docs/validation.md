# Validation Report

Local verification on Windows (2026-12-24) using the locked `uv` environment with the official Python MCP SDK (`mcp 2.3.0`) and Tree-sitter C#.

| Check | Observed result |
| --- | --- |
| MCP unit & stdio suite (`tests/test_mcp.py`) | **22 tests passing**, including stdio tool discovery/invocation, stale `Library/PackageCache` rejection, Unity 6 `projectResolution.json` pinned & branch Git caches, constructors/fields/constants/enum members/long properties, `AND`/comparison/tier/bilingual/camelCase search ranking, `cheetah/` isolation, frontmatter and `{% version %}` marker lookups, and verified addon UPM IDs. |
| Skill regression suite (`scripts/test*.py`) | **111 tests passing** across `test_scripts.py` and `test_v04.py`..`test_v09.py`. |
| Official PurrDocs cache (`sync_sources.py --refresh` + `purrnet-expert-cache index`) | **395 Markdown files** synchronized at commit `901e08bfbb29d53de125235260b475aebb697ac2`, **394 indexed pages** and **2,438 passages** (schema v2). File hashes verified; 0 missing `SUMMARY.md` targets; 218 routed pages, 105 prelaunch `cheetah/` pages isolated, 0 critical unrouted pages. |
| Static pack & authoring audits (`validate_skill.py`, `audit_doc_links.py`, `audit_skill_authoring.py`) | Passing on structure, links, frontmatter, Python AST across `scripts/`, `src/purrnet_expert_mcp/`, and `tests/`. (`validate_skill.py --release` continues to enforce clean distribution trees without local cache.) |

## Limits & Next Priorities

Automated tests cover synthetic Unity projects, offline Git sync, and deterministic activation/routing proxies. Real Unity compilation, multi-client/dedicated-server gameplay tests, and spontaneous model activation rates in Codex/Claude Code still require live benchmarks (see [MCP_COMPARATIVE_PLAN.md](../evals/MCP_COMPARATIVE_PLAN.md)).

1. Add full semantic Roslyn resolution against Unity assemblies, scripting defines, and generated/inherited APIs.
2. Run live comparative benchmarks with real agents and compile Unity C# scenarios.
3. Support optional pinned upstream C# source lookup when local package sources are absent.
4. Keep historical Stray Help triage scenarios linked to live regression suites with explicit dates and version bounds.
