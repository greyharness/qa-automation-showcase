"""Writes site/index.html linking the latest test reports for GitHub Pages.

usage: python scripts/build_index.py <site dir> <result> <sha> <run id>
"""
import sys
from datetime import datetime, timezone
from pathlib import Path

REPO = "greyharness/qa-automation-showcase"
SUITES = [("ui", "UI (Playwright)"), ("api", "API (requests)"), ("selfcheck", "Tooling self-check")]


def main(site: str, result: str, sha: str, run_id: str) -> None:
    site_dir = Path(site)
    rows = []
    for key, label in SUITES:
        if (site_dir / f"{key}.html").exists():
            rows.append(f'<li><a href="{key}.html">{label}</a></li>')
        else:
            rows.append(f"<li>{label}: no report this run</li>")
    ok = result == "success"
    when = datetime.now(timezone.utc).strftime("%Y-%m-%d %H:%M UTC")
    html = f"""<!doctype html>
<html lang="en"><head><meta charset="utf-8"><meta name="viewport" content="width=device-width, initial-scale=1">
<title>Test reports</title>
<style>
body{{background:#0d1117;color:#c9d1d9;font:16px/1.6 system-ui,sans-serif;max-width:640px;margin:48px auto;padding:0 16px}}
a{{color:#58a6ff}} .ok{{color:#3fb950}} .bad{{color:#f85149}} small{{color:#8b949e}}
</style></head><body>
<h1>Latest test run</h1>
<p class="{'ok' if ok else 'bad'}">{'All suites passed' if ok else 'Something failed'}</p>
<ul>{''.join(rows)}</ul>
<p><small>{when} · commit <a href="https://github.com/{REPO}/commit/{sha}">{sha[:7]}</a> ·
<a href="https://github.com/{REPO}/actions/runs/{run_id}">run log</a> ·
<a href="https://github.com/{REPO}">repo</a></small></p>
</body></html>
"""
    (site_dir / "index.html").write_text(html, encoding="utf8")


if __name__ == "__main__":
    main(*sys.argv[1:5])
