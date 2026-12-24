# Structural Audit: PurrNet Expert vs `edgegap-purrnet`

Reference audited: https://github.com/edgegap/llm-agent-skills/tree/main/skills/edgegap-purrnet — `main` commit **`fd510ba826ea29ab359e70e185d2e650ef6827de`**. Compared `SKILL.md`, four references, Unity/Docker/matchmaker assets, and root eval files **`evals/purrnet-evals.json`** and **`evals/purrnet-routing-eval.json`** (located at repo root, outside the skill directory).

## Audited comparison

| Dimension | `edgegap-purrnet` | `purrnet-expert` (pre-v0.8) | Current design |
|---|---|---|---|
| Scope | Focused: Edgegap dedicated hosting & matchmaking | Broad: API, prediction, sync, bugs, components | Keep broad PurrNet scope + clear handoffs |
| Frontmatter | Symptoms + triggers + exclusions | Good FR/EN coverage, too much hosting overlap | Concise description with explicit Edgegap handoff |
| `SKILL.md` entry | ~12.5 KB, numbered phases and checks | ~19 KB, dense priority rules | Compact entrypoint loading focused references |
| Workflows | Local -> Docker -> deploy -> matchmaker -> 2 clients -> stop | Single generic phase | Dedicated workflows: feature, bug, dedicated, prediction, Edgegap |
| Project edits | Runtime bootstrap without scene churn | Minimal-change advice without procedure | Preserve Editor host + clones; inspect start flags first |
| Assets | Tested config, C#, `.meta`, `link.xml`, Docker/matchmaker | Uncompiled illustrative snippets | Keep explicit illustrative marking + verification tools |
| Evidence | PurrNet Incremental sample + 2 built clients + Edgegap server | Python static checks only | D0-D6 evidence contract + manifest/evidence validator |
| Evaluations | 3 rich scenarios + positive/negative routing | Many JSON evals, no E2E harness | File/log-checked scenarios + real-agent E2E plans |
| Security | API secrets, registry, billing cleanup | Generic warning | Cloud checklist in handoff; never copy secrets |

## Key design decisions & upstream updates (Dec 2026)

1. **Keep the skills cleanly separated**: Edgegap SDK, port `7777`, Dockerfile, matchmaker tickets, and auto-stop belong in `edgegap-purrnet`, not forced onto local servers, free PurrRelay, or Gameye.
2. **PurrNet `v1.27.0` Edgegap strip**: PurrNet `v1.27.0` removed built-in Edgegap auto-setup from `UDPTransport`, `WebTransport`, and its asmdefs (`game-server-hosting/edgegap.md` confirms no built-in Edgegap integration). Use Edgegap's Unity plugin (`com.edgegap.unity-servers-plugin`) and `ARBITRIUM_PORTS_MAPPING` if reading container ports dynamically.
3. **PurrBackend Game Hosts (Early Access)**: `services/backend/game-hosts.md` adds an optional path to launch Edgegap or Gameye dedicated servers from PurrNet lobbies/matchmaking via Cloud Code (default remains player-hosted over free PurrRelay).
4. **Evidence boundaries**: `edgegap-purrnet` reports testing against Unity 6000.3.11f1, PurrNet `dev`, and Edgegap SDK 3.5.5+. Our repo does not reproduce that run; always lock and inspect the user project's actual package versions rather than blindly recommending "latest".
5. **Host-specific bugs & async startup**: Retain `[ObserversRpc]` without `runLocally: true` (e.g. `ResourceSpawner.InitSeed`) and async `StartClient()` (`Disconnected` immediately after call) as generic dedicated-readiness checks without blindly modifying every RPC or transport.
6. **Negative routing**: Pure `SyncVar` tasks must not trigger Edgegap; explicit Edgegap hosting routes to `edgegap-purrnet`; NGO/FishNet-only tasks trigger neither (`evals/v0.8-routing.json`).

## Validation distinction

Our Python test suites verify scanners, routing, MCP tools, and contracts. **They do not benchmark models, compile Unity, build Docker images, or test live Codex/Claude activation.** For real E2E verification, run `evals/V08_E2E_PLAN.md` and `evals/V09_REAL_AGENT_PLAN.md` against a real Unity project.
