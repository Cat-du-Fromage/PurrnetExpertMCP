#!/usr/bin/env python3
"""Check version-gated PurrDocs sections against installed package versions.

Does not rewrite docs or claim that PurrDocs/main matches the package API. A
moving Git ref is NOT an exact version. Exact source signatures win over docs.
"""
from __future__ import annotations
import argparse
import json
from pathlib import Path
import re
import sys

from purrnet_common import docs_checkout, parse_version, satisfies

HERE=Path(__file__).resolve().parents[1]
CACHE=docs_checkout(HERE)
FRONT=re.compile(r'^---\s*\n([\s\S]*?)\n---',re.M)
MARKER=re.compile(r'^\s*{%\s*version\s+range=["\']([^"\']+)["\']\s*%}\s*$')
ENDMARKER=re.compile(r'^\s*{%\s*endversion\s*%}\s*$')
FENCE=re.compile(r'^ {0,3}(`{3,}|~{3,})(.*)$')
SHA=re.compile(r'[0-9a-fA-F]{40}')


def _read_json(path:Path):
    try:
        data=json.loads(path.read_text(encoding='utf-8-sig'))
        return data if isinstance(data,dict) else {}
    except (OSError,ValueError):
        return {}


def detect(project:Path,package):
    """Fail closed when installed sources disagree or lack manifest/lock activation.

    Unity may retain stale PackageCache and example Assets packages simultaneously;
    picking an unreferenced PackageCache entry would silently bless the wrong API version.
    """
    name='dev.purrnet.purrdiction' if package=='prediction' else 'dev.purrnet.purrnet'
    manifest=_read_json(project/'Packages'/'manifest.json').get('dependencies',{})
    manifest=manifest if isinstance(manifest,dict) else {}
    lock_deps=_read_json(project/'Packages'/'packages-lock.json').get('dependencies',{})
    lock_deps=lock_deps if isinstance(lock_deps,dict) else {}
    requested=manifest.get(name)
    lock_entry=lock_deps.get(name) if isinstance(lock_deps.get(name),dict) else {}
    declared=requested is not None or bool(lock_entry)
    lock_source=lock_entry.get('source')
    locked=lock_entry.get('version') if lock_source!='git' and parse_version(lock_entry.get('version')) else None
    lock_hash=lock_entry.get('hash')
    revision=lock_hash.lower() if lock_source=='git' and isinstance(lock_hash,str) and SHA.fullmatch(lock_hash) else None

    embedded=[]; assets=[]; cached=[]
    for origin,paths in (
        ('embedded',list((project/'Packages').glob('*/package.json')) if (project/'Packages').is_dir() else []),
        ('assets',[project/'Assets'/('PurrDiction' if package=='prediction' else 'PurrNet')/'package.json']),
        ('cache',list((project/'Library'/'PackageCache').glob('*/package.json')) if (project/'Library'/'PackageCache').is_dir() else []),
    ):
        for path in sorted(set(paths)):
            if not path.is_file():continue
            data=_read_json(path)
            if data.get('name')==name and parse_version(data.get('version')):
                item=(data['version'],str(path.relative_to(project)),path.parent)
                if origin=='embedded':embedded.append(item)
                elif origin=='assets':assets.append(item)
                else:cached.append(item)

    if embedded or assets:
        found=embedded+assets
    elif not declared:
        if cached:
            return None,'INACTIVE: residual Library/PackageCache without manifest or lockfile activation'
        return None,None
    else:
        found=cached
        if revision and found:
            resolution=_read_json(project/'Library'/'PackageManager'/'projectResolution.json').get('outputs',{})
            locator=lock_entry.get('version')
            matched=[]
            if isinstance(resolution,dict) and isinstance(locator,str) and (requested is None or requested==locator):
                loc_ref=locator.rpartition('#')[2].lower() if '#' in locator else ''
                if not (SHA.fullmatch(loc_ref) and loc_ref!=revision):
                    rec=resolution.get(f'{name}@{locator}')
                    if isinstance(rec,dict) and rec.get('name')==name and rec.get('source')=='git' and isinstance(rec.get('resolvedPath'),str):
                        try:res_path=Path(rec['resolvedPath']).resolve()
                        except OSError:res_path=None
                        if res_path is not None:
                            matched=[x for x in found if x[2].resolve()==res_path and x[0]==rec.get('version')]
            if not matched:
                tagged={x[1]:suf for x in found if re.fullmatch(r'[0-9a-f]{7,40}',suf:=x[2].name.rpartition('@')[2].lower())}
                by_rev=[x for x in found if revision.startswith(tagged.get(x[1],'unmatched'))]
                matched=by_rev or [x for x in found if x[1] not in tagged]
            found=matched
            if not found:
                return None,'UNVERIFIED: cached sources do not match resolved Git revision'
        elif lock_source=='git' and not revision:
            return None,'UNVERIFIED: Git lockfile entry has no resolved commit hash'

    if locked:
        agreeing=[x for x in found if x[0]==locked]
        if agreeing:return agreeing[0][0],agreeing[0][1]+' (lock matched)'
        if found:return None,'AMBIGUOUS: lock version '+locked+' conflicts with local sources '+','.join(sorted(set(v for v,_,_ in found)))
        return locked,'Packages/packages-lock.json (source not available: verify SHA)'
    unique=sorted(set(v for v,_,_ in found))
    if len(unique)==1:return found[0][0],found[0][1]
    if len(unique)>1:return None,'AMBIGUOUS: multiple local source versions '+','.join(unique)
    return None,None

def gate_ranges(md):
    found=[]
    lines=md.splitlines()
    first_line=1
    front=FRONT.match(md)
    if front:
        f=re.search(r'^version:\s*["\']?([^\n"\']+)',front[1],re.M)
        if f:found.append({'scope':'page','line':1,'range':f[1].strip()})
        first_line=md.count('\n',0,front.end())+2
    fence=''
    stack=[]
    for number,line in enumerate(lines[first_line-1:],first_line):
        if match:=FENCE.match(line):
            ticks=match[1]
            if not fence:fence=ticks
            elif ticks[0]==fence[0] and len(ticks)>=len(fence) and not match[2].strip():fence=''
            continue
        if fence:continue
        if open_m:=MARKER.match(line):
            entry={'scope':'block','line':number,'end_line':len(lines),'range':open_m[1]}
            found.append(entry)
            stack.append(entry)
        elif ENDMARKER.match(line) and stack:
            stack.pop()['end_line']=number
    return found

def main():
    p=argparse.ArgumentParser(description=__doc__)
    p.add_argument('page',type=Path,help='Page path relative to PurrDocs clone or an absolute Markdown file')
    p.add_argument('--docs',type=Path,default=CACHE)
    p.add_argument('--project',type=Path)
    p.add_argument('--package',choices=['prediction','core'])
    p.add_argument('--version',help='Exact installed package version, overrides --project')
    p.add_argument('--json',action='store_true')
    p.add_argument('--strict',action='store_true',help='exit 2 for unknown version/gate, 3 for excluded scope')
    p.add_argument('--at-line',type=int,help='Check only a chosen documentation line and its enclosing gates (recommended for mixed-version pages)')
    a=p.parse_args();filepath=a.page if a.page.is_absolute() else a.docs/a.page
    if not filepath.is_file():p.error(f'Page not found: {filepath}')
    pkg=a.package or ('prediction' if 'client-side-prediction' in filepath.parts else 'core')
    ver=a.version;source='--version'
    if not ver and a.project:ver,source=detect(a.project.resolve(),pkg)
    version=parse_version(ver)
    if ver and version is None:p.error('Version must be exact SemVer (e.g. 1.4.0 or 1.5.0-beta.17)')
    gates=gate_ranges(filepath.read_text(encoding='utf-8-sig',errors='replace'))
    if a.at_line is not None and a.at_line < 1:
        p.error('--at-line must be >= 1')
    enriched=[]
    for g in gates:
        ok=satisfies(version,g['range'])
        match='unknown' if ok is None else 'applicable' if ok else 'excluded'
        affects=(g['scope']=='page' or a.at_line is None or g['line']<=a.at_line<=g['end_line'])
        enriched.append(dict(g,status=match,relevant_to_selected_scope=affects))
    selected=[g for g in enriched if g['relevant_to_selected_scope']]
    unknown=not version or any(g['status']=='unknown' for g in selected)
    excluded=any(g['status']=='excluded' for g in selected)
    verdict='UNKNOWN' if unknown else 'EXCLUDED' if excluded else 'ALLOWED_BY_DOCUMENT_GATES_ONLY'
    result={'page':str(filepath),'package':pkg,'version':ver,'version_source':source,'version_exact':bool(version),
            'checked_line':a.at_line,'verdict':verdict,'gates':enriched,
            'note':'This is only a documentation range check. Even ALLOWED requires inspection of installed C# API and a Unity build.'}
    if a.json:print(json.dumps(result,ensure_ascii=False,indent=2))
    else:
        print('Page:',filepath,'| Package:',pkg,'| Exact version:',ver or 'UNKNOWN','| Verdict:',verdict)
        for g in enriched:print(f"  {g['scope']} line {g['line']}: {g['range']} => {g['status']} ({'relevant' if g['relevant_to_selected_scope'] else 'other version block'})")
        print(result['note'])
    if a.strict and unknown:return 2
    if a.strict and excluded:return 3
    return 0
if __name__=='__main__':raise SystemExit(main())
