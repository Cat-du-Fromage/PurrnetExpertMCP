#!/usr/bin/env python3
"""Inspect Unity version + all installed PurrNet family packages (source refs, hashes, local paths).

Purely observational, Python standard library, no network and no modifications.
"""
import argparse
import json
from pathlib import Path
import sys

PREFIX = "dev.purrnet."
KNOWN_ASSETS = {
    "PurrNet": "dev.purrnet.purrnet",
    "PurrDiction": "dev.purrnet.purrdiction",
    "PurrLobby": "dev.purrnet.purrlobby",
    "PurrVoice": "dev.purrnet.voice",
    "PurrUI": "dev.purrnet.ui",
    "PurrServices": "dev.purrnet.services",
    "PurrLay": "dev.purrnet.purrlay",
    "HostMigration": "dev.purrnet.host-migration",
    "PurrNetEOSTransport": "dev.purrnet.eostransport",
    "PurrNet-Facepunch": "dev.purrnet.facepunch",
    "PurrNet-Dissonance": "dev.purrnet.dissonance",
    "PurrNet-Conversion-Tool": "dev.purrnet.conversion",
    "PurrSave": "dev.purrnet.saving",
    "PurrPipes": "dev.purrnet.purrpipes",
    "PurrMonitor": "dev.purrnet.monitor",
    "PurrDiagnostics": "dev.purrnet.diagnostics",
    "PlatformOrchestrator": "dev.purrnet.platformorchestrator",
}


def read_json(path, warnings):
    try:
        return json.loads(path.read_text(encoding="utf-8-sig"))
    except FileNotFoundError:
        return None
    except (OSError, ValueError) as exc:
        warnings.append(f"Cannot read {path}: {exc}")
        return None


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("project", type=Path, nargs="?", default=Path.cwd())
    args = parser.parse_args()
    project = args.project.expanduser().resolve()
    if not project.is_dir():
        parser.error("Unity project directory not found")
    warnings = []
    manifest = read_json(project / "Packages" / "manifest.json", warnings) or {}
    lock = read_json(project / "Packages" / "packages-lock.json", warnings) or {}
    deps = manifest.get('dependencies', {})
    locked = lock.get('dependencies', {})
    if not isinstance(deps, dict): deps = {}
    if not isinstance(locked, dict): locked = {}

    unity = None
    verfile = project / "ProjectSettings" / "ProjectVersion.txt"
    if verfile.is_file():
        for line in verfile.read_text(encoding="utf-8-sig", errors="replace").splitlines():
            if line.startswith('m_EditorVersion:'):
                unity = line.partition(':')[2].strip()
                break

    locations = []
    embedded = project / "Packages"
    if embedded.is_dir():
        locations.extend(embedded.glob("*/package.json"))
    cache = project / "Library" / "PackageCache"
    if cache.is_dir():
        locations.extend(cache.glob("*/package.json"))
    for folder in KNOWN_ASSETS:
        locations.append(project / 'Assets' / folder / 'package.json')
    # Additional packages nested in Assets, limited to first three levels.
    assets_dir = project / 'Assets'
    if assets_dir.is_dir():
        for pattern in ('*/package.json', '*/*/package.json', '*/*/*/package.json'):
            locations.extend(assets_dir.glob(pattern))

    resolution = read_json(project / 'Library' / 'PackageManager' / 'projectResolution.json', warnings) or {}
    resolution_outputs = resolution.get('outputs', {})
    if not isinstance(resolution_outputs, dict):
        resolution_outputs = {}

    found = {}
    for path in sorted(set(locations)):
        if not path.is_file() or path.is_symlink():
            continue
        obj = read_json(path, warnings)
        if isinstance(obj, dict) and obj.get('name', '').startswith(PREFIX):
            key = obj['name']
            rel = path.relative_to(project).as_posix()
            origin = 'cache' if rel.startswith('Library/PackageCache/') else 'embedded' if rel.startswith('Packages/') else 'assets'
            found.setdefault(key, []).append({
                'path': str(path.relative_to(project)),
                'origin': origin,
                'version': obj.get('version'),
                'unity_minimum': obj.get('unity'),
            })
    names = sorted(set(k for k in deps if k.startswith(PREFIX)) |
                   set(k for k in locked if k.startswith(PREFIX)) | set(found))
    packages = []
    for key in names:
        spec = deps.get(key)
        lockinfo = locked.get(key) or {}
        if not isinstance(lockinfo, dict): lockinfo = {}
        declared = spec is not None or bool(lockinfo)
        branch = spec.split('#', 1)[1] if isinstance(spec, str) and '#' in spec else None
        local_entries = found.get(key, [])
        if not declared and local_entries and all(e['origin'] == 'cache' for e in local_entries):
            warnings.append(f"Residual Library/PackageCache entry for {key} without manifest or lockfile activation; not treated as active.")
            active_entries = []
        else:
            active_entries = local_entries
        resolved_path = None
        locator = lockinfo.get('version') if isinstance(lockinfo.get('version'), str) else spec
        if isinstance(locator, str):
            rec = resolution_outputs.get(f"{key}@{locator}")
            if isinstance(rec, dict) and isinstance(rec.get('resolvedPath'), str):
                resolved_path = rec['resolvedPath']
        if isinstance(spec, str) and branch and branch in ('release', 'dev', 'main'):
            warnings.append(f"Moving branch for {key}: {branch}; inspect the lockfile hash.")
        if declared and not active_entries:
            warnings.append(f"Source for {key} not found in common local locations; API cannot be proven yet.")
        packages.append({
            'name': key,
            'declared': declared,
            'manifest_spec': spec,
            'requested_git_ref': branch,
            'lock_version': lockinfo.get('version'),
            'lock_source': lockinfo.get('source'),
            'lock_hash': lockinfo.get('hash'),
            'unity_resolved_path': resolved_path,
            'local_packages': active_entries,
            'all_local_candidates': local_entries,
        })
    if not packages:
        warnings.append('No dev.purrnet.* package found in manifest, lock or installed sources.')
    has_prediction = any(p['name'] == 'dev.purrnet.purrdiction' and (p['declared'] or p['local_packages']) for p in packages)
    print(json.dumps({
        'project': str(project),
        'unity_version': unity,
        'packages': packages,
        'purrdiction_detected': has_prediction,
        'purrnet_core_detected': any(p['name'] == 'dev.purrnet.purrnet' and (p['declared'] or p['local_packages']) for p in packages),
        'warnings': warnings,
    }, indent=2, ensure_ascii=False))
    return 0


if __name__ == '__main__':
    sys.exit(main())
