#!/usr/bin/env python3
"""Refresh only explicitly approved public portfolio metadata. Never query private repos."""
from datetime import datetime, timezone
from pathlib import Path
from urllib.error import HTTPError, URLError
from urllib.request import Request, urlopen
import json
import sys

ROOT = Path(__file__).resolve().parents[1]
INDEX = ROOT / "index.html"
ALLOWLIST = {
    "rooks-field-companion": "matthewharcourtijc-oss/rooks-field-companion",
    "harcom-cyclopedia": "matthewharcourtijc-oss/harcom-cyclopedia",
}
HEADERS = {
    "Accept": "application/vnd.github+json",
    "User-Agent": "HARCOM-public-portfolio-refresh",
    "X-GitHub-Api-Version": "2022-11-28",
}


def get_json(url):
    request = Request(url, headers=HEADERS)
    with urlopen(request, timeout=15) as response:
        if response.status != 200:
            raise RuntimeError(f"GitHub API HTTP {response.status}")
        return json.loads(response.read().decode("utf-8"))


def main():
    html = INDEX.read_text(encoding="utf-8")
    # Headings are deliberately split across semantic HTML elements. Validate
    # the actual local profile links instead of searching raw HTML for text.
    for required_link in ("field-companion.html", "cyclopedia.html", "black-circuit.html"):
        if f'href="{required_link}"' not in html:
            raise SystemExit(f"Missing expected public project link: {required_link}")

    projects = {}
    for slug, full_name in ALLOWLIST.items():
        repo = get_json("https://api.github.com/repos/" + full_name)
        if (repo.get("full_name", "").lower() != full_name.lower()
                or repo.get("private") is not False
                or repo.get("visibility") != "public"):
            raise RuntimeError(f"Public identity/visibility check failed for {slug}")
        release = None
        try:
            raw = get_json("https://api.github.com/repos/" + full_name + "/releases/latest")
            release = {
                "tag": str(raw.get("tag_name", ""))[:40],
                "published_at": raw.get("published_at"),
                "url": raw.get("html_url"),
            }
        except HTTPError as exc:
            if exc.code != 404:
                raise
        projects[slug] = {
            "repository": full_name,
            "visibility": "public",
            "latest_release": release,
            "last_push": repo.get("pushed_at"),
            "url": repo.get("html_url"),
        }

    snapshot = {
        "generated_at": datetime.now(timezone.utc).isoformat(),
        "source": "allowlisted public GitHub repository and latest-release metadata",
        "projects": projects,
    }
    (ROOT / "public-portfolio-status.json").write_text(
        json.dumps(snapshot, indent=2, ensure_ascii=False) + "\n", encoding="utf-8"
    )
    print("PASS: refreshed public metadata for " + ", ".join(sorted(projects)))
    print("PASS: private repositories were not queried")
    print("PASS: website content was not rewritten by the metadata refresh")


if __name__ == "__main__":
    try:
        main()
    except (HTTPError, URLError, TimeoutError, RuntimeError, ValueError, KeyError) as exc:
        print("REFRESH FAILED CLOSED: " + str(exc), file=sys.stderr)
        raise SystemExit(1)
