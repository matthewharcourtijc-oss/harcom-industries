#!/usr/bin/env python3
"""Stage only approved website files for a deterministic Pages artifact."""
from pathlib import Path
import shutil
from validate_public_site import ROOT, PAGES, ERROR_PAGE, validate

ASSETS = ("assets/site.css", "favicon.svg", "Meta_AI_harcom_industries_spiced_cutout_20261026_191056.png", "robots.txt", "sitemap.xml")


def main():
    results = validate(ROOT)
    for result in results: print(result)
    if any(not result.startswith("PASS:") for result in results):
        raise SystemExit("Refusing to stage an invalid public website.")
    output = ROOT / "_site"
    if output.exists(): shutil.rmtree(output)
    output.mkdir(parents=True)
    for name in PAGES + (ERROR_PAGE,) + ASSETS:
        source = ROOT / name
        if not source.is_file(): raise SystemExit("Missing approved publication file: " + name)
        destination = output / name
        destination.parent.mkdir(parents=True, exist_ok=True)
        shutil.copy2(source, destination)
    status = ROOT / "public-portfolio-status.json"
    if status.is_file(): shutil.copy2(status, output / status.name)
    print("PASS: staged only approved HTML pages and local assets; excluded repository tooling and policy source files.")


if __name__ == "__main__": main()
