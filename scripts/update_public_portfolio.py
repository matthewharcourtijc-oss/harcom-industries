#!/usr/bin/env python3
"""Refresh only explicitly approved public portfolio metadata. Never query private repos."""
from datetime import datetime, timezone
from html import escape
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json, re, sys

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
ALLOWLIST = {
    "rooks-field-companion": "matthewharcourtijc-oss/rooks-field-companion",
    "harcom-cyclopedia": "matthewharcourtijc-oss/harcom-cyclopedia",
}
HEADERS = {"Accept":"application/vnd.github+json","User-Agent":"HARCOM-public-portfolio-refresh","X-GitHub-Api-Version":"2022-11-28"}

def get_json(url):
    req = Request(url, headers=HEADERS)
    with urlopen(req, timeout=15) as response:
        if response.status != 200: raise RuntimeError(f"GitHub API HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))

def main():
    html = INDEX.read_text(encoding="utf-8")
    for required in ("Rook’s Field Companion", "HARCOM Cyclopedia"):
        if required not in html: raise SystemExit(f"Missing expected portfolio card: {required}")
    result = {}
    for slug, full_name in ALLOWLIST.items():
        repo = get_json("https://api.github.com/repos/" + full_name)
        if repo.get("full_name","").lower() != full_name.lower() or repo.get("private") is not False or repo.get("visibility") != "public":
            raise RuntimeError(f"Public identity/visibility check failed for {slug}")
        release = None
        try:
            raw = get_json("https://api.github.com/repos/" + full_name + "/releases/latest")
            release = {"tag":str(raw.get("tag_name",""))[:40],"published_at":raw.get("published_at"),"url":raw.get("html_url")}
        except HTTPError as exc:
            if exc.code != 404: raise
        result[slug] = {"repository":full_name,"visibility":"public","latest_release":release,"last_push":repo.get("pushed_at"),"url":repo.get("html_url")}
    release = result["rooks-field-companion"]["latest_release"]
    if release and release["tag"]:
        tag = escape(release["tag"])
        html = html.replace("Live · v0.9.9", "Live · " + tag)
        html = re.sub(r"Version 0\\.9\\.9 is the current public consumer release\\.", "Version " + tag + " is the latest published public release.", html)
    else:
        html = html.replace("Live · v0.9.9", "Public project · no tagged release detected")
        html = re.sub(r"Version 0\\.9\\.9 is the current public consumer release\\.", "No published release was detected during the latest refresh.", html)
    html = html.replace('<span class="tag build">Private development</span></div>\\n          <h3>HARCOM Cyclopedia</h3>', '<span class="tag build">Public development</span></div>\\n          <h3>HARCOM Cyclopedia</h3>')
    html = html.replace('<span class="quiet-link">Private repository · Development details withheld</span>', '<a href="https://github.com/matthewharcourtijc-oss/harcom-cyclopedia" rel="noopener noreferrer">View public repository</a>')
    (ROOT / "public-portfolio-status.json").write_text(json.dumps({"generated_at":datetime.now(timezone.utc).isoformat(),"source":"allowlisted public GitHub repository and release metadata","projects":result},indent=2,ensure_ascii=False)+"\\n",encoding="utf-8")
    INDEX.write_text(html,encoding="utf-8")
    print("PASS: public metadata refreshed for " + ", ".join(sorted(result)))
    print("PASS: no private repositories queried")

if __name__ == "__main__":
    try: main()
    except (HTTPError,URLError,TimeoutError,RuntimeError,ValueError,KeyError) as exc:
        print("REFRESH FAILED CLOSED: " + str(exc),file=sys.stderr)
        raise SystemExit(1)
