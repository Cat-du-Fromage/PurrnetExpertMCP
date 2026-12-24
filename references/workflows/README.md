# Workflows, in Minimal Order

An agent must not read the entire skill on every request. Choose **one route**, then open only the references that the task triggers. Official pages and installed C# source remain authoritative for signatures and versions.

| Developer intent | Route | Completion criterion |
|---|---|---|
| "Add a networked feature" | [feature.md](feature.md) | Two peers observe the same authoritative result, with permissions and late join |
| "My RPC fails / jitter / bug" | [bug.md](bug.md) | Root cause isolated, reproduction before/after, and regression check |
| "Works on host, fails on dedicated server" | [dedicated.md](dedicated.md) | Headless server without local client owns the world and two clients play |
| "I want rollback / client-side prediction" | [prediction.md](prediction.md) | Reconciled simulation, non-duplicated view effects, and degraded network testing |
| "Deploy on Edgegap / matchmaking" | [edgegap-handoff.md](edgegap-handoff.md) | Handoff to `edgegap-purrnet` with verified boundary interfaces |

For every route: inspect first, preserve working project setup, verify APIs in the installed package, document Unity Inspector steps, and **never mark a step validated without proof**. See [acceptance.md](../validation/acceptance.md).

Evidence gates: D0 hypothesis, D1 doc, D2 signatures, D3 compile/build, D4 two clients, D5 dedicated, D6 stress/security. Static regex checks are signals, never D3+ proof.
