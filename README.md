# doc-wiki-links

Resolves `[[wikilinks]]`, backlinks, orphan notes, and broken anchors across Markdown vaults. A Python package for document parsing, diffing, and publishing that runs locally, with a test suite designed to pass completely offline.

## Problem

Wiki vaults rot quietly: renamed notes break links and orphans accumulate. This scanner resolves targets by stem/path, checks heading anchors, and maps the backlink graph.

## Quickstart

1. Install:

```bash
python -m venv .venv && source .venv/bin/activate
pip install -e ".[dev]"
```

2. Scan a vault:

```bash
doc-wiki-links vault/ --json
```

3. Fail CI on broken links:

```bash
doc-wiki-links vault/ --fail-on-broken
```

## Architecture

Links parse `[[target|display]]` and `[[target#anchor]]`. Resolution tries exact stem (case-insensitive) then path-suffix match; anchors validate against slugified headings. Orphans are notes with no inbound resolved links.

## Usage

```python
from doc_wiki_links import scan_vault

report = scan_vault("vault")
print(report["orphans"])
```

CLI flags: positional `vault`, `--json`, and `--fail-on-broken`.

## License

Apache-2.0. See [LICENSE](LICENSE).
