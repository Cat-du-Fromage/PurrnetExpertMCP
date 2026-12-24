# Workflow E — Collaboration with `edgegap-purrnet` (No Duplication)

The `edgegap/llm-agent-skills` workflow validates an end-to-end Edgegap pipeline (`local dedicated -> Docker -> direct deploy -> matchmaker -> 2 clients -> shutdown`) with concrete Unity assets, logs, and assertions. `purrnet-expert` remains **general-purpose**: keep gameplay/networking analysis here and let `edgegap-purrnet` own Edgegap product deployment. Read `references/edgegap-comparison.md`.

## Handoff interface

**`purrnet-expert` hands off to `edgegap-purrnet`**: exact Unity version, resolved PurrNet package/lock versions, scene name and `NetworkManager` setup, existing auto-start flags, active transport and port, flagged `isHost`/`ObserversRpc` items, authoritative world verification scenario, and permission boundaries. Produce a concise `HANDOFF.md` or summary with file paths and line numbers, containing **no secrets**.

**`edgegap-purrnet` owns**: plugin/SDK configuration, dedicated boot wiring, internal vs external port mapping, Linux server build, `Dockerfile`/`.dockerignore`, container registry and allocation, client connector, matchmaker, auto-stop, and deployment logs/tests. **Do not assume** Edgegap, Docker, or Unity CLI access is available; separate local code changes from manual steps. Never place Edgegap tokens in client builds, project assets, logs, or versioned files.

**`purrnet-expert` then verifies** that server deployment edits did not regress ownership, local host workflow, authoritative gameplay, late join, or RPCs; re-check gates D2–D5. Never reintroduce `isHost` shortcuts merely to satisfy an Editor prefab.

## Routing examples

- "My `SyncVar` does not sync" → `purrnet-expert` only.
- "The world is empty on a dedicated server" (no Edgegap mention) → `purrnet-expert` generic dedicated audit.
- "I want Find Match on Edgegap with PurrNet" → `edgegap-purrnet` owns deployment; `purrnet-expert` consulted for gameplay/networking fixes if needed.
- "I need a self-hosted Linux PurrNet server" → `purrnet-expert` (generic dedicated workflow), without forcing Edgegap.
- "Mirror or FishNet on Edgegap" → corresponding networking skills, **not** `purrnet-expert`.

## Definition of done

An Edgegap deployment is only complete after an actual headless server, two clients, external allocation, matchmaker, and clean shutdown are verified. Never mask missing cloud access: deliver ready-to-test edits and `HANDOFF.md` listing remaining manual steps instead of claiming a successful deployment.
