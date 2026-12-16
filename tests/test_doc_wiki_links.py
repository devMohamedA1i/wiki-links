import json

from doc_wiki_links import scan_vault
from doc_wiki_links.cli import main


def make_vault(root):
    (root / "index.md").write_text("# Home\nSee [[guide]] and [[missing]] and [[guide#install]].\n")
    (root / "guide.md").write_text("# Guide\n## Install\nBack to [[index]].\n")
    (root / "lonely.md").write_text("# Lonely\nNo links here.\n")
    return root


def test_backlinks_orphans_broken(tmp_path):
    report = scan_vault(make_vault(tmp_path))
    assert report["total_notes"] == 3
    assert report["orphans"] == ["lonely.md"]
    broken_targets = {b["target"] for b in report["broken"]}
    assert broken_targets == {"missing"}
    assert report["backlinks"]["guide.md"] == ["index.md"]
    assert report["backlinks"]["index.md"] == ["guide.md"]


def test_cli(tmp_path, capsys):
    make_vault(tmp_path)
    assert main([str(tmp_path), "--json", "--fail-on-broken"]) == 1
    payload = json.loads(capsys.readouterr().out)
    assert payload["total_notes"] == 3
