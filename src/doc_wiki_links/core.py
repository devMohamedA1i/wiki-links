"""Wikilink resolution, backlinks, orphans, and broken anchors for vaults."""

from __future__ import annotations

import re
from collections import defaultdict
from pathlib import Path

WIKILINK_RE = re.compile(r"\[\[([^\]]+)\]\]")
HEADING_RE = re.compile(r"^#{1,6}\s+(.+?)\s*$", re.M)


def slugify_heading(text):
    return re.sub(r"[^a-z0-9]+", "-", str(text).lower()).strip("-")


def extract_links(text):
    links = []
    for match in WIKILINK_RE.finditer(str(text)):
        raw = match.group(1).strip()
        target, sep, remainder = raw.partition("|")
        display = remainder.strip() if sep else target.strip()
        target_part, hash_sep, anchor = target.strip().partition("#")
        links.append(
            {
                "target": target_part.strip(),
                "anchor": anchor.strip() if hash_sep else None,
                "display": display,
                "raw": raw,
            }
        )
    return links


def scan_vault(root):
    base = Path(root)
    notes = {}
    for path in sorted(base.rglob("*.md")):
        rel = str(path.relative_to(base))
        stem = path.stem
        text = path.read_text(encoding="utf-8", errors="ignore")
        headings = [slugify_heading(h) for h in HEADING_RE.findall(text)]
        notes[rel] = {
            "path": rel,
            "stem": stem,
            "text": text,
            "headings": headings,
            "links": extract_links(text),
        }
    by_stem = {}
    for rel, note in notes.items():
        by_stem.setdefault(note["stem"].lower(), []).append(rel)
    backlinks = defaultdict(set)
    broken = []
    resolved = []
    for rel, note in notes.items():
        for link in note["links"]:
            target = link["target"]
            candidates = by_stem.get(target.lower(), [])
            if not candidates:
                for cand_rel in notes:
                    if cand_rel.lower().endswith(
                        "/" + target.lower() + ".md"
                    ) or cand_rel.lower() == (target.lower() + ".md"):
                        candidates = [cand_rel]
                        break
            if not candidates:
                broken.append({"from": rel, **link})
                continue
            dest = sorted(candidates)[0]
            anchor_ok = True
            if link["anchor"]:
                anchor_ok = slugify_heading(link["anchor"]) in notes[dest]["headings"]
            entry = {"from": rel, "to": dest, "anchor_ok": anchor_ok, **link}
            resolved.append(entry)
            if not anchor_ok:
                broken.append({**entry, "reason": "missing-anchor"})
            backlinks[dest].add(rel)
    inbound = {rel: sorted(srcs) for rel, srcs in backlinks.items()}
    orphans = sorted(rel for rel in notes if rel not in inbound)
    return {
        "notes": {rel: {"stem": n["stem"], "headings": n["headings"]} for rel, n in notes.items()},
        "resolved": resolved,
        "broken": broken,
        "backlinks": inbound,
        "orphans": orphans,
        "total_notes": len(notes),
    }
