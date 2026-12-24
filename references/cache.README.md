# Official PurrDocs Cache (Optional)

This cache folder **is not included in distributed archives**. For a complete offline Markdown copy, run:

```bash
python scripts/sync_sources.py
python scripts/docs_catalog.py coverage
```

The script clones the full `PurrNet/PurrDocs` repository into `references/cache/official-docs/` and writes `docs-index.json` with the exact commit SHA and file hashes. The skill guides under `references/` remain usable even without syncing. Do not redistribute this cache without reviewing upstream licensing.

Setting `PURRNET_DOCS_DIR` to the absolute path of the checkout lets installed skill copies and the MCP server share the same cache. Build the SQLite FTS5 index beside the inventory from this repository with `uv run --no-sync purrnet-expert-cache index`. Skill scripts read the Markdown checkout directly.

## Stray Help Archive (Opt-In, Separate from PurrDocs)

```bash
python scripts/sync_stray_archive.py
python scripts/search_stray_archive.py 'NetworkTransform' --limit 8
```

This script downloads the pinned historical commit from `nmban/Purrnet-Stray_Help` locally without overwriting tracked files or redistributing it. Discord transcripts are historical, non-normative, and potentially sensitive; inspect only small excerpts for diagnostic hypotheses. `references/cache/` is Git-ignored and excluded from release archives.
