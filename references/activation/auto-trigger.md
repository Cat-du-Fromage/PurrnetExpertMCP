# Automatic Triggering: Contract and Limits

**The model selects a skill from its `name` and `description` frontmatter.** `scripts/route_docs.py` runs **after** activation and does not directly influence model selection. No wording inside `SKILL.md` can guarantee spontaneous loading across all models.

## Intended Triggers

1. **Explicit mention**: PurrNet, PurrDiction, PurrLobby, PurrVoice, PurrBackend/PurrServices, Host Migration, `NetworkTransform`, `NetworkBehaviour`, `SyncVar`, `ServerRpc`, `PredictionManager`, and other official symbols across authoring, debugging, review, or compilation errors.
2. **Implicit context in a known PurrNet project**: multiplayer symptoms such as remote player jitter, unsynced projectiles, late join issues, owner vs. server authority, scene loading, client inventory, dedicated servers, matchmaking, desync, lag, or packet loss.
3. **Project files**: `Packages/manifest.json`, `Packages/packages-lock.json`, or embedded `Packages/*/package.json` declaring `dev.purrnet.*`, or C# files importing `PurrNet` or subclassing `NetworkBehaviour` / `PredictedIdentity`.
4. **Cooperation**: PurrNet gameplay + Edgegap deployment -> use both skills when installed; defer Edgegap cloud operations to `edgegap-purrnet`.

## Anti-Triggers (Out of Scope)

Do not activate for offline Unity work: local shaders, single-player saves, offline UI/HUDs, local cameras, editor cosmetics, or **FishNet/Mirror/NGO** projects without PurrNet (unless explicitly migrating to PurrNet).

## Installation

- **Codex**: Install `purrnet-expert/` under `.agents/skills/` in the Unity project; the frontmatter description drives implicit activation, and an optional `AGENTS.md` block reinforces implicit networking triggers.
- **Claude Code**: Install `purrnet-expert/` under `.claude/skills/` with model invocation enabled (do not set `disable-model-invocation: true`). An optional `CLAUDE.md` block adds project context.
- Use `scripts/install_activation.py <PROJECT> --target both --apply` **only** when both skill installations exist. Without `--apply`, the script performs a read-only dry run; `--remove --apply` removes only the managed delimited block while preserving surrounding lines.
- These instructions are textual guidance, not a deterministic hook system. Offline tests validate metadata, paths, and routing heuristics, not real LLM trigger rates.

## Validating Activation on Real Agents

Run positive and negative prompts from `evals/activation-cases.json` in fresh agent sessions where the skill is visible in the catalog. Record `loaded` (`SKILL.md` opened), `references_read`, `API_verified`, and `no_wrong_activation`. Compare with and without `AGENTS.md` / `CLAUDE.md` across model versions and log false negatives. `scripts/test_v06.py` is only a **deterministic proxy** and does not measure real LLM activation.

## Real-Agent Test Report Template

| Field | Value |
| --- | --- |
| Agent / version | ... |
| Project detected as PurrNet | yes / no |
| Prompt | ... |
| Self-selected skill | yes / no / not verifiable |
| Routes selected | ... |
| Guides actually read | ... |
| Root cause of any miss | ... |

## Avoiding Skill Collision Between PurrNet and Edgegap

- Requests solely about PurrNet `SyncVar`, ownership, prediction, Host Migration, or gameplay code -> `purrnet-expert`, not Edgegap.
- Requests explicitly involving **Edgegap cloud** (Docker, app/version deployment, matchmaker, external port mapping, self-stop) -> `edgegap-purrnet` as primary implementer, with `purrnet-expert` reviewing PurrNet gameplay/authority changes if needed.
- Generic dedicated server **without Edgegap** -> `purrnet-expert`; do not introduce Edgegap dependencies.
- Mirror/FishNet/NGO-only projects -> do not select `purrnet-expert`, even on Edgegap, unless migrating to PurrNet.
- `scripts/cross_skill_selector.py "<prompt>" [--purrnet-project]` and `evals/v0.8-routing.json` are static **proxies**; real spontaneous activations must be observed in live agent sessions.
