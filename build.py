#!/usr/bin/env python3
"""Build index.html from guide.template.html, embedding the three runbooks
and stamping 'Last updated' in CET/CEST (Europe/Vienna).

Usage: python3 build.py            # stamps the current time
       python3 build.py "24 Nov 2026, 09:15 CET"
"""
import json, sys
from datetime import datetime
from pathlib import Path
from zoneinfo import ZoneInfo

root = Path(__file__).resolve().parent
import os
# FLOP_TEMPLATE / FLOP_OUT let a draft template build to its own file without touching the live page.
tpl_name = os.environ.get("FLOP_TEMPLATE", "guide.template.html")
out_name = os.environ.get("FLOP_OUT", "index.html")
tpl = (root / tpl_name).read_text(encoding="utf-8")

runbooks = {}
for role in ("agent", "miner", "validator"):
    name = f"FLOP-{role}-runbook.md"
    runbooks[role] = {"name": name, "text": (root / name).read_text(encoding="utf-8")}
# "</" -> "<\/" keeps the JSON from closing the <script> tag; JS reads it back as "</".
rb_json = json.dumps(runbooks, ensure_ascii=False).replace("</", "<\\/")

if len(sys.argv) > 1:
    updated = sys.argv[1]
else:
    now = datetime.now(ZoneInfo("Europe/Vienna"))
    updated = now.strftime("%-d %b %Y, %H:%M ") + now.tzname()

out = tpl.replace("{{RUNBOOKS_JSON}}", rb_json).replace("{{UPDATED}}", updated)
assert "{{" not in out, "unfilled placeholder"
(root / out_name).write_text(out, encoding="utf-8")
if out_name == "index.html" and (root / "deploy").is_dir():  # Vercel deploy folder: ships index.html only
    (root / "deploy" / "index.html").write_text(out, encoding="utf-8")
    og = root / "og" / "flop-testnet-post.png"  # social preview card (1600x900)
    if og.is_file():
        (root / "deploy" / "card-3.png").write_bytes(og.read_bytes())  # bump the name to bust X's image cache
    og4 = root / "og" / "flop-guide-card-v2.png"  # v2 social card (1600x900), used by the v2 page
    if og4.is_file():
        (root / "deploy" / "card-6.png").write_bytes(og4.read_bytes())
print(f"{out_name} written ({len(out.encode()) // 1024} KB), last updated {updated}")
