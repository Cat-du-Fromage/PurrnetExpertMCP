#!/usr/bin/env python3
"""Find literal symbols in the resolved PurrNet, PurrDiction and addon Unity C# sources."""
import argparse
import json
from pathlib import Path
import re
import sys

ASSETS = [
    'PurrNet', 'PurrDiction', 'PurrLobby', 'PurrVoice', 'PurrUI', 'PurrServices', 'PurrLay',
    'HostMigration', 'PurrNetEOSTransport', 'PurrNet-Facepunch', 'PurrNet-Dissonance',
    'PurrNet-Conversion-Tool', 'PurrSave', 'PurrPipes', 'PurrMonitor', 'PurrDiagnostics',
    'PlatformOrchestrator',
]
PREFIX = 'dev.purrnet.'
SHA = re.compile(r'[0-9a-fA-F]{40}')


def _read_json(path: Path) -> dict:
    try:
        data = json.loads(path.read_text(encoding='utf-8-sig'))
        return data if isinstance(data, dict) else {}
    except (OSError, ValueError):
        return {}


def _active_cache_folders(project: Path) -> list[Path]:
    cache = project / 'Library' / 'PackageCache'
    if not cache.is_dir():
        return []
    manifest = _read_json(project / 'Packages' / 'manifest.json').get('dependencies', {})
    manifest = manifest if isinstance(manifest, dict) else {}
    locked = _read_json(project / 'Packages' / 'packages-lock.json').get('dependencies', {})
    locked = locked if isinstance(locked, dict) else {}
    outputs = _read_json(project / 'Library' / 'PackageManager' / 'projectResolution.json').get('outputs', {})
    outputs = outputs if isinstance(outputs, dict) else {}
    declared = {k for k in (manifest.keys() | locked.keys()) if isinstance(k, str) and k.startswith(PREFIX)}
    if not declared:
        return []
    by_pkg: dict[str, list[tuple[Path, str | None]]] = {}
    for folder in sorted(cache.iterdir()):
        if not folder.is_dir() or folder.is_symlink() or not folder.name.startswith(PREFIX):
            continue
        pkg = _read_json(folder / 'package.json')
        name = pkg.get('name') or folder.name.partition('@')[0]
        if name in declared:
            by_pkg.setdefault(name, []).append((folder, pkg.get('version')))
    selected: list[Path] = []
    for name, entries in sorted(by_pkg.items()):
        lock = locked.get(name) if isinstance(locked.get(name), dict) else {}
        lock_source = lock.get('source')
        lock_ver = lock.get('version') if lock_source != 'git' else None
        lock_hash = lock.get('hash') if lock_source == 'git' and isinstance(lock.get('hash'), str) and SHA.fullmatch(lock.get('hash')) else None
        chosen = []
        if lock_hash:
            locator = lock.get('version')
            if isinstance(locator, str):
                rec = outputs.get(f'{name}@{locator}')
                if isinstance(rec, dict) and isinstance(rec.get('resolvedPath'), str):
                    try:
                        rp = Path(rec['resolvedPath']).resolve()
                        chosen = [f for f, _ in entries if f.resolve() == rp]
                    except OSError:
                        pass
            if not chosen:
                chosen = [f for f, _ in entries if lock_hash.lower().startswith(f.name.rpartition('@')[2].lower())]
        elif lock_ver:
            chosen = [f for f, v in entries if v == lock_ver]
        if not chosen and len(entries) == 1 and not lock_hash:
            chosen = [entries[0][0]]
        selected.extend(chosen)
    return selected


def roots(project: Path):
    candidates = [project / 'Assets' / name for name in ASSETS]
    pkg = project / 'Packages'
    if pkg.is_dir():
        candidates.extend(
            x for x in sorted(pkg.iterdir())
            if x.is_dir() and not x.is_symlink() and x.name.startswith(PREFIX)
        )
    candidates.extend(_active_cache_folders(project))
    unique = set()
    for folder in candidates:
        if folder.is_dir() and not folder.is_symlink() and folder.resolve() not in unique:
            unique.add(folder.resolve())
            yield folder


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument('project', type=Path)
    p.add_argument('symbol')
    p.add_argument('--limit', type=int, default=80)
    args = p.parse_args()
    project = args.project.expanduser().resolve()
    if not project.is_dir(): p.error('Unity project not found')
    if not args.symbol.strip(): p.error('Empty symbol')
    if not 1 <= args.limit <= 1000: p.error('Limit must be 1..1000')
    matched = 0
    folders = list(roots(project))
    if not folders:
        print('No installed PurrNet/PurrDiction C# package found. Resolve Unity packages.', file=sys.stderr)
        return 2
    checked = set()
    for root in folders:
        for file in sorted(root.rglob('*.cs')):
            if file in checked or file.is_symlink() or '.git' in file.parts: continue
            checked.add(file)
            try:
                if file.stat().st_size > 2_000_000: continue
                for n, line in enumerate(file.read_text(encoding='utf-8-sig', errors='replace').splitlines(), 1):
                    if args.symbol in line:
                        print(f'{file.relative_to(project)}:{n}: {line.strip()[:250]}')
                        matched += 1
                        if matched >= args.limit:
                            print(f'Limit reached ({args.limit}).')
                            return 0
            except OSError:
                continue
    print(f'{matched} occurrence(s); packages searched: {len(folders)}')
    return 0 if matched else 1


if __name__ == '__main__':
    raise SystemExit(main())
