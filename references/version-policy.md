# Version Policy and Conflict Resolution

Online docs and `dev` code can describe APIs missing from `release` or the project's installed Unity package. Always follow official release/pinning guidance in `readme/releases-and-stability.md`: PurrNet uses SemVer (`release` for production, `dev` for pre-releases, or pinned tags such as `#v1.27.0`), supports Unity 2022.3+ (including Unity 6), and maintains 1.x public API compatibility with breaking changes reserved for `2.0.0`.

## Version detection in the project

Prefer MCP `get_purrnet_project_context` (fallback: `python scripts/inspect_project.py /path/to/UnityProject`). Compare in order:

- `Packages/manifest.json` -> `dependencies["dev.purrnet.*"]`: requested spec (Git URL, tag/branch, registry, or local path).
- `Packages/packages-lock.json` -> `dependencies["dev.purrnet.*"]`: resolved version and Git commit hash.
- `Library/PackageManager/projectResolution.json` (Unity 6) and `Packages/dev.purrnet.*/package.json`, `Library/PackageCache/dev.purrnet.*@*/package.json`, or `Assets/PurrNet/package.json`.
- `ProjectSettings/ProjectVersion.txt` for the exact Unity version.

When a manifest uses moving refs like `#release` or `#dev`, resolve the locked commit hash in `packages-lock.json` before assuming a revision.

## Concrete outdated-source examples

Observed on **2026-12-24**:
- `PurrNet/PurrNet`: `release` = **`v1.27.0`**, `dev` = **`v1.28.0-beta.10`**.
- `PurrNet/PurrDiction`: `release` = **`v1.6.0`**, `dev` = **`v1.7.0-beta.3`**.
- `PurrNet/HostMigration`: **`v1.0.1`** (`v1.1.0-preview.1` preview; requires **PurrNet `>= 1.27.0`**).
- `PurrNet/PurrServices`: **`v1.5.0`** stable (`v1.6.0-beta.9` dev: `MatchmakingTicketWatch`/`WatchTicket`, `CheckNameAsync`/`RenamePlayerAsync`, `PurrTelemetry`, `UnityIapStoreBuyer`); `PurrNet/PurrLobby`: **`v1.2.0`** stable (`v2.0.0-beta.3` dev: removes `PurrUI` dependency with bundled `UIKit`); `PurrVoice` (`dev.purrnet.voice`): **`1.0.0-beta.97`** (MIT/free).

By contrast, the pinned Stray Help archive covers up to `v1.20.0`, sometimes cites the old `BlenMiner/PurrNet` URL, and contains outdated claims (e.g., "no Dissonance integration", "PurrTransport dev-only", or "PurrVoice paid Early Access"). Treat any archived advice as a dated hypothesis and verify against current docs and installed code.

## Evidence labels shown to the user

- Confirmed in project C# source: **Verified (local package)**.
- Confirmed only at an official commit/branch: **Verified (commit/branch)**.
- Mentioned only in docs: **Documented, not compiled here**.
- From an archived FAQ/Discord message: **Historical / to verify**.
- No source found: **Hypothesis** — never invent APIs.

Cite file/repo, URL, version or commit, check date, and branch restriction. On conflict, the **exact C# code installed in Unity** wins.

## Per-package resolution & versioned API gates

Resolve every package independently (`dev.purrnet.purrnet`, `dev.purrnet.purrdiction`, `dev.purrnet.host-migration`, `dev.purrnet.voice`, `dev.purrnet.services`, `dev.purrnet.purrlobby`, `dev.purrnet.ui`, `dev.purrnet.eostransport`, `dev.purrnet.facepunch`, etc.). A project can combine a newer core with an older addon.

Key versioned milestones:
- **PurrNet core**: `>= 1.20.0`: `INetworkTransformPositionTransform` floating-origin position transforms; `>= 1.23.0`: `StatisticsManager.hasPingEstimate` (and `>= 1.23.0-beta.19` for PurrVoice scene-scoped receiver filter lookup); `>= 1.24.0`: `PurrTransportUtils.MeasureRelayServersAsync`; `>= 1.26.0`: Client-Only Builds (`[StripInClientOnlyBuild]`), Host Migration core hooks, Facepunch support, Addressables auto-release; **`>= 1.27.0`**: Edgegap auto-setup stripped from `UDPTransport`/`WebTransport`, `NetworkManager.ReceiveNow()`, `PurrTransport` Local Discovery, HostMigration `v1.0.1` min core; **`v1.28.0-beta.1..10` (`dev`)**: Consensus scaling 8 -> 64 players, `PurrTransport` `HostLoopback` (in-process host loopback), `PlayerSpawner` waiting for host promotion.
- **PurrDiction**: `< 1.4.0` vs `>= 1.4.0`: automatic `NetworkIdentity` mirroring in predicted prefabs, `PredictedIdentitySpawner` obsolete, lag-compensation gates, `PredictedIfOwnedWithSoftFallback`; **`>= 1.5.0`**: `PredictedViewAttachment`; **`>= 1.6.0`**: `ModifyExtrapolatedInput` also called on server, adaptive relay clock, host-migration support (`onPromotedToServer`).

Run `check_purrnet_compatibility` (or `scripts/check_doc_versions.py <relative-page> --project <UnityProject> --strict`) to evaluate `{% version range="..." %}` blocks and frontmatter `version` against the installed package, and confirm symbols with `get_purrnet_api` / `find_api.py`. During doc refreshes, `scripts/sync_sources.py` preserves `docs-index.previous.json` so `scripts/docs_drift.py` can flag changed pages.

## Historical bug comparison

`python scripts/historical_issues.py "<SYMPTOM>" --project <UnityProject>` compares the resolved version against the reported historical fix (`older_than_claimed_fix` / `at_or_after_claimed_fix`, using PurrDiction version for `PREDICTION_*` and core version otherwise; `CONFLICTING` disables comparison when lockfile and installed package disagree). Never freeze `1.20.0`, `1.25.0`, or `1.27.0` as permanent "latest" — always read the project's resolved package version.
