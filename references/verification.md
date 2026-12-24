# Evidence levels, checklist, and definition of "done"

| Level | Permitted phrasing | Required evidence |
| --- | --- | --- |
| P0 | Hypothesis | Unverified symbol or proposed design |
| P1 | Documented | Link to official doc with date and version context |
| P2 | Verified in source | Signature confirmed in installed package source or exact upstream commit |
| P3 | Compiled | Unity compiles project scripts cleanly (Editor/build log) |
| P4 | Locally verified | Host + clone / multi-client scene run with observed behavior |
| P5 | Dedicated-server verified | Headless server build + 2 remote clients with confirmed logs and world state |
| P6 | Deployment verified | Real hosted environment with end-to-end verification (when requested) |

The `assets/unity/*.cs` files in this repository are **P1/P2 educational examples** checked against PurrNet `v1.27.0` / PurrDiction `v1.6.0` source signatures, **not Unity-compiled here**. Validate and adapt them to the project's installed package revision.

## Essential verification dimensions

- **Host**: `OnSpawned(bool asServer)` handles both roles cleanly with no double logic or double spawns.
- **Owner client**: permitted RPCs and owner-auth sync work as designed.
- **Non-owner client**: unauthorized writes/RPCs are rejected; `ownerOnly` data does not leak.
- **Dedicated server**: server initializes and runs world state with no local client.
- **Late join**: durable state reconstructs cleanly; `bufferLast` RPCs used only where appropriate.
- **Disconnect / reconnect / host migration**: no leaks or duplicates; cookies, ownership, scenes, and `ClientDisconnectInfo.wasKicked` behave as expected.
- **Transport**: real ports, TLS/protocol, NAT/relay behavior, latency/loss, and reconnect.
- **Security**: malformed/forged requests and spam fail server validation.
- **Build**: `.asmdef`, package versions, ILPP codegen, stripping (`StripCodeMode` / `ClientOnlyBuilds`), and IL2CPP target build.

Never report assertions from `evals/` as runtime evidence unless those tests were actually executed.
