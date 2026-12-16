"""CLI for doc-wiki-links."""

from __future__ import annotations

import argparse
import json
import sys
from pathlib import Path

from . import __version__
from .core import scan_vault


def build_parser():
    p = argparse.ArgumentParser(
        prog="doc-wiki-links", description="Analyse wikilinks in a Markdown vault."
    )
    p.add_argument("vault", nargs="?", default=".", type=Path)
    p.add_argument("--json", action="store_true")
    p.add_argument("--fail-on-broken", action="store_true")
    p.add_argument("--version", action="version", version=f"%(prog)s {__version__}")
    return p


def main(argv=None):
    args = build_parser().parse_args(argv)
    try:
        report = scan_vault(args.vault)
        if args.json:
            print(json.dumps(report, indent=2))
        else:
            print(
                f"notes={report['total_notes']} broken={len(report['broken'])} "
                f"orphans={len(report['orphans'])}"
            )
            for entry in report["broken"]:
                print(f"broken: {entry['from']} -> [[{entry['target']}]]")
            for orphan in report["orphans"]:
                print(f"orphan: {orphan}")
        return 1 if args.fail_on_broken and report["broken"] else 0
    except Exception as exc:
        print(f"error: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
