#!/usr/bin/env python3
"""Build demo/index.html (+ artifact.html fragment): one self-contained page from the template + triage.js + the sample data.
Usage: python3 demo/build.py
"""
import json
from pathlib import Path

here = Path(__file__).parent
root = here.parent
data = json.loads((root / "data" / "client-inbox.json").read_text(encoding="utf-8"))
payload = {
    "inbox": data["inbox"],
    "tickets": data["open_tickets_export"]["tickets"],
    "exported_at": data["open_tickets_export"]["exported_at"],
}
page = (here / "index.template.html").read_text(encoding="utf-8")
js = (here / "triage.js").read_text(encoding="utf-8")
assert "/*__TRIAGE_JS__*/" in page and "/*__DATA_JSON__*/" in page
# '</' inside inline JSON/JS could close the script tag early
safe = lambda s: s.replace("</", "<\\/")
page = page.replace("/*__TRIAGE_JS__*/", safe(js)).replace("/*__DATA_JSON__*/", safe(json.dumps(payload, ensure_ascii=False)))
# fragment: what the Artifact host wraps in its own skeleton
(here / "artifact.html").write_text(page, encoding="utf-8")
# standalone: what GitHub Pages / double-click needs (doctype, charset, viewport, small reset)
head = ('<!doctype html>\n<html lang="en"><head><meta charset="utf-8">'
        '<meta name="viewport" content="width=device-width, initial-scale=1, viewport-fit=cover">'
        '<style>:root{color-scheme:light}body{margin:0}img{max-width:100%}[hidden]{display:none!important}</style></head><body>\n')
(here / "index.html").write_text(head + page + "\n</body></html>\n", encoding="utf-8")
print(f"Wrote {here / 'index.html'} (standalone) and {here / 'artifact.html'} (fragment), {len(page) // 1024} KB")
