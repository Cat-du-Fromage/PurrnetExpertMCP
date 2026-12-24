"""Rank commit-pinned documentation passages and retrieve exact references."""

import json
import re
from pathlib import Path
from urllib.parse import quote

from purrnet_common import parse_version, satisfies

from .indexer import cache_state, markdown_path, read_index

WORDS = re.compile(r"[^\W_]+", re.UNICODE)
STOP = frozenset((
    "a an and are be been being can do does for from get gets getting had has have here how in into is it its just "
    "my not of on only or other others our still that the their there these this those to use used using vs versus was "
    "were what when where which why with without your "
    "a à apres après au aux autre autres avec ce ces cette comment cours dans de des du en est et il ils je la le les "
    "leur leurs ma mais mes mon ne nos nous on ou par pas plus pour qui sa se ses son sur ta tes tout tous très tu un "
    "une vos vous arrive arriver"
).split())
BILINGUAL_SYNONYMS = {
    "scene": ("scene",),
    "scène": ("scene",),
    "vide": ("empty", "scene", "spawn"),
    "vie": ("health", "syncvar"),
    "points": ("health",),
    "sante": ("health", "syncvar"),
    "santé": ("health", "syncvar"),
    "synchronise": ("syncvar", "sync"),
    "synchroniser": ("syncvar", "sync"),
    "synchronisation": ("syncvar", "sync"),
    "joueur": ("player",),
    "joueurs": ("player",),
    "deuxieme": ("client", "late", "join"),
    "deuxième": ("client", "late", "join"),
    "dedie": ("dedicated", "server"),
    "dédié": ("dedicated", "server"),
    "serveur": ("server",),
    "visibilite": ("visibility",),
    "visibilité": ("visibility",),
    "proprietaire": ("owner", "ownership"),
    "propriétaire": ("owner", "ownership"),
    "predit": ("predicted",),
    "prédit": ("predicted",),
    "prediction": ("prediction", "predicted"),
    "prédiction": ("prediction", "predicted"),
    "balle": ("projectile",),
    "tir": ("projectile",),
    "inventaire": ("inventory", "synclist"),
    "voix": ("voice", "purrvoice"),
    "micro": ("microphone", "voice"),
    "latence": ("latency", "jitter"),
    "saccade": ("jitter", "interpolation"),
    "tremble": ("jitter", "interpolation"),
    "hebergement": ("hosting",),
    "hébergement": ("hosting",),
    "migrer": ("converting", "migration"),
    "migration": ("converting", "migration"),
    "hote": ("host",),
    "hôte": ("host",),
    "paquet": ("packet",),
    "paquets": ("packet",),
    "reconnexion": ("reconnect", "cookie", "disconnect", "migration"),
    "reconnecter": ("reconnect", "cookie", "disconnect"),
    "reconnection": ("reconnect", "cookie", "disconnect"),
    "deconnexion": ("disconnect", "connection", "player"),
    "déconnexion": ("disconnect", "connection", "player"),
    "partie": ("session", "lobby", "connection"),
    "choisir": ("sync", "rpc", "broadcast"),
    "difference": ("sync", "rpc", "broadcast"),
    "différence": ("sync", "rpc", "broadcast"),
}
SYMBOL_ALIASES = {
    "isawaitingmigrationrejoin": ("host", "migration", "events", "state", "reconnect"),
    "onpromotedtoserver": ("host", "migration", "promoted", "server"),
    "hostmigrationorchestrator": ("host", "migration", "getting", "started"),
    "hostmigrationrules": ("host", "migration", "cookie", "rules"),
    "clientdisconnectinfo": ("connection", "player", "events", "disconnect"),
    "scenecleanupmode": ("host", "migration", "scene", "disconnect"),
    "setscenecleanupmodeondisconnect": ("host", "migration", "scene", "disconnect"),
    "purrnet_client_only_builds": ("code", "stripping", "serveronly", "client"),
    "stripinclientonlybuild": ("code", "stripping", "serveronly", "client"),
    "networklod": ("network", "visibility", "distance", "condition"),
    "networklodprofile": ("network", "visibility", "distance", "condition"),
    "ilodscheduler": ("network", "visibility", "distance", "condition"),
    "inetworktransformpositiontransform": ("network", "transform", "floating", "origin"),
    "inetworkrigidbodypositiontransform": ("network", "rigidbody", "floating", "origin"),
    "acquirevisibility": ("predicted", "visibility", "hidefrom", "showto"),
    "hostmigrationtransportadapter": ("host", "migration", "transport", "adapters"),
    "createbot": ("bots", "fake", "player", "network"),
    "simulate_network": ("simulating", "latency", "packet", "loss"),
    "dedicatedgameserver": ("game", "server", "hosting", "dedicated"),
    "purrdictionprofiler": ("client", "side", "prediction", "profiler"),
}
CAMEL_SPLIT = re.compile(r"[A-Z]+(?=[A-Z][a-z]|\d|\b)|[A-Z]?[a-z]+|\d+")
COMPARE_CUES = frozenset({"vs", "versus", "choose", "choisir", "compare", "comparer", "difference", "différence"})


def document_compatibility(product: str, conditions: list[str], context: dict | None) -> dict:
    package = (context or {}).get(product) or {}
    version = parse_version(package.get("version"))
    checks = [{"range": gate, "matches": satisfies(version, gate)} for gate in conditions]
    if any(check["matches"] is False for check in checks):
        status = "verified_incompatible"
    elif not conditions:
        status = "requires_source_inspection"
    elif any(check["matches"] is None for check in checks):
        status = "unknown"
    else:
        status = "verified_compatible"
    return {
        "status": status, "scope": "documented_version_conditions", "product": product,
        "version": package.get("version"), "version_source": package.get("version_source"),
        "conditions": checks,
    }


def evidence(row, commit: str, context: dict | None, excerpt: str) -> dict:
    path = row["path"]
    start, end = row["line_start"], row["line_end"]
    product = row["product"]
    conditions = json.loads(row["conditions"])
    return {
        "path": path, "title": row["title"], "section": row["section"], "product": product,
        "line_start": start, "line_end": end, "reference": f"{path}:{start}",
        "source": "official_purrdocs", "commit": commit, "sha256": row["sha256"],
        "url": f"https://github.com/PurrNet/PurrDocs/blob/{commit}/{quote(path)}#L{start}-L{end}",
        "excerpt": excerpt, "version_conditions": conditions,
        "compatibility": document_compatibility(product, conditions, context) if context else None,
    }


def expand_terms(preferred: list[str]) -> list[str]:
    expanded = []
    for term in preferred:
        low = term.casefold()
        mapped = BILINGUAL_SYNONYMS.get(low)
        if mapped:
            expanded.extend(mapped)
        else:
            expanded.append(term)
    return list(dict.fromkeys(expanded))


def split_identifier_terms(raw_query: str) -> list[str]:
    pieces = []
    for token in re.findall(r"[A-Za-z0-9_]+", raw_query):
        low = token.casefold()
        if low in SYMBOL_ALIASES:
            pieces.extend(SYMBOL_ALIASES[low])
            continue
        subparts = [p for part in token.split("_") if part for p in CAMEL_SPLIT.findall(part)]
        if len(subparts) > 1:
            pieces.extend(p for p in subparts if len(p) > 2 and p.casefold() not in STOP)
    return list(dict.fromkeys(pieces))


def is_conversion_query(terms: list[str]) -> bool:
    low = {t.casefold() for t in terms}
    if low & {"mirror", "fishnet", "convert", "converting", "conversion"}:
        return True
    return any(t.startswith("migrat") for t in low) and not (low & {"host", "hote", "hôte"})


def search_docs(docs: Path, query: str, product: str, limit: int, context: dict | None) -> dict:
    terms = WORDS.findall(query)[:20]
    if not terms:
        raise ValueError("Search requires at least one letter or digit.")
    preferred = list(dict.fromkeys(term for term in terms if term.casefold() not in STOP)) or list(dict.fromkeys(terms))
    expanded = expand_terms(preferred)
    conversion_ok = is_conversion_query(terms)
    exact = '"' + " ".join(terms) + '"'
    all_raw = " AND ".join(f'"{word}"' for word in preferred) if len(preferred) > 1 else None
    all_expanded = " AND ".join(f'"{word}"' for word in expanded) if len(expanded) > 1 and expanded != preferred else None
    or_terms = list(dict.fromkeys([*preferred, *expanded]))
    fallback = " OR ".join(f'"{word}"' for word in or_terms)
    primary_queries = list(dict.fromkeys(q for q in (exact, all_raw, all_expanded, fallback) if q))
    id_terms = split_identifier_terms(query)
    identifier_queries = []
    if id_terms:
        if len(id_terms) > 1:
            identifier_queries.append(" AND ".join(f'"{w}"' for w in id_terms))
        identifier_queries.append(" OR ".join(f'"{w}"' for w in id_terms))

    def run_tier(connection, match: str, primary: dict, secondary: dict, row_limit: int | None = None) -> None:
        fetch = row_limit if row_limit is not None else limit * 3
        candidates = connection.execute("""
            SELECT p.*, snippet(fulltext, 3, '', '', ' … ', 36) AS excerpt
            FROM fulltext JOIN passages p ON p.id = fulltext.rowid
            WHERE fulltext MATCH ?
              AND ((? = 'all' AND p.product != 'cheetah') OR p.product = ?)
            ORDER BY
                CASE
                    WHEN p.tier = 'technical'
                         AND p.path NOT LIKE 'community-guides/%'
                         AND (? = 1 OR p.path NOT LIKE 'getting-started/converting-to-purrnet/%') THEN 0
                    WHEN p.tier = 'technical' AND p.path LIKE 'community-guides/%' THEN 1
                    WHEN p.tier = 'legacy' THEN 2
                    ELSE 3
                END,
                bm25(fulltext, 4.0, 5.0, 3.0, 1.0),
                p.id
            LIMIT ?
        """, (match, product, product, int(conversion_ok), fetch))
        for row in candidates:
            is_demoted = (
                row["tier"] != "technical"
                or (not conversion_ok and row["path"].startswith("getting-started/converting-to-purrnet/"))
            )
            bucket = secondary if is_demoted else primary
            bucket.setdefault(row["id"], row)

    with read_index(docs) as (connection, metadata):
        primary_rows = {}
        secondary_rows = {}
        is_comparison = bool({t.casefold() for t in terms} & COMPARE_CUES) and len(preferred) >= 2
        if is_comparison:
            for term in preferred[:limit]:
                per_term_primary = {}
                run_tier(connection, f'"{term}"', per_term_primary, secondary_rows, row_limit=4)
                for row_id, row in per_term_primary.items():
                    if row_id not in primary_rows:
                        primary_rows[row_id] = row
                        break
        for match in primary_queries:
            if len(primary_rows) >= limit:
                break
            run_tier(connection, match, primary_rows, secondary_rows)
        if not primary_rows and identifier_queries:
            for match in dict.fromkeys(identifier_queries):
                if len(primary_rows) >= limit:
                    break
                run_tier(connection, match, primary_rows, secondary_rows)
        ordered = list(primary_rows.values())[:limit]
        if len(ordered) < limit:
            for row_id, row in secondary_rows.items():
                if row_id not in primary_rows:
                    ordered.append(row)
                    if len(ordered) >= limit:
                        break
        commit = metadata["commit_sha"]
        return {
            "status": "ok", "cache_status": cache_state(docs, metadata), "commit": commit,
            "results": [evidence(row, commit, context, row["excerpt"][:550]) for row in ordered],
        }


def lookup_document(docs: Path, reference: str, context: dict) -> dict:
    match = re.fullmatch(r"(.+\.md)(?::([1-9]\d{0,6}))?", reference)
    if not match:
        raise ValueError("Use a PurrDocs path ending in .md, optionally followed by :line.")
    path, line = markdown_path(match[1]).as_posix(), int(match[2]) if match[2] else None
    with read_index(docs) as (connection, metadata):
        commit = metadata["commit_sha"]
        base = {"reference": reference, "commit": commit, "cache_status": cache_state(docs, metadata)}
        if line is not None:
            rows = connection.execute(
                "SELECT * FROM passages WHERE path = ? AND line_start <= ? AND line_end >= ?",
                (path, line, line),
            ).fetchall()
            if not rows:
                first = connection.execute(
                    "SELECT * FROM passages WHERE path = ? ORDER BY line_start LIMIT 1", (path,),
                ).fetchone()
                if first is not None and line < first["line_start"]:
                    rows = [first]
        else:
            rows = connection.execute(
                "SELECT * FROM passages WHERE path = ? ORDER BY line_start LIMIT 101", (path,),
            ).fetchall()
        if not rows:
            return {**base, "status": "unknown", "reason": "No indexed passage covers this reference."}
        if line is not None:
            row = rows[0]
            item = evidence(row, commit, context, row["body"])
            return {**base, **item["compatibility"], "evidence": item}
        scopes = {}
        for row in rows:
            gates = row["conditions"]
            if gates not in scopes:
                item = evidence(row, commit, context, row["body"][:350])
                scopes[gates] = item
        if len(scopes) > 1 or len(rows) > 100:
            return {
                **base, "status": "requires_source_inspection",
                "reason": "The page has different version scopes or exceeds the page inspection limit. Pass path.md:line.",
                "scopes": list(scopes.values())[:8],
            }
        item = next(iter(scopes.values()))
        return {**base, **item["compatibility"], "evidence": item}
