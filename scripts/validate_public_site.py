#!/usr/bin/env python3
"""Offline-first validation for the approved public HARCOM Industries website."""
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import unquote, urlsplit
from xml.etree import ElementTree as ET
import json
import re

ROOT = Path(__file__).resolve().parents[1]
BASE_URL = "https://matthewharcourtijc-oss.github.io/harcom-industries/"
PAGES = ("index.html", "services.html", "contact.html", "privacy-policy.html", "terms.html",
         "refunds.html", "security-policy.html", "projects.html", "approach.html",
         "field-companion.html", "cyclopedia.html", "black-circuit.html", "copyright.html")
ERROR_PAGE = "404.html"
CSP = ("default-src 'none'", "img-src 'self'", "style-src 'self'", "script-src 'none'",
       "connect-src 'none'", "object-src 'none'", "base-uri 'none'",
       "form-action 'none'", "frame-src 'none'")
ALLOWED_REPOS = {"harcom-industries", "rooks-field-companion", "harcom-cyclopedia"}
PRIVATE_MARKERS = ("internal-only:", "confidential project:", "[private programme]")
SECRET_PATTERNS = (re.compile(r"AKIA[0-9A-Z]{16}"),
                   re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
                   re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),
                   re.compile(r"xox[baprs]-[A-Za-z0-9-]{15,}"),
                   re.compile(r"-----BEGIN (?:RSA |OPENSSH |EC |)PRIVATE KEY-----"))


def local_target(root, current_page, raw_url):
    parsed = urlsplit(raw_url)
    if parsed.scheme or parsed.netloc:
        return None
    path = unquote(parsed.path)
    target = current_page if not path else (
        root / path.lstrip("/") if path.startswith("/") else current_page.parent / path)
    target = target.resolve()
    if not target.is_relative_to(root.resolve()):
        raise ValueError("path escapes site root: " + raw_url)
    if target.is_dir():
        target = target / "index.html"
    return target


class PageAudit(HTMLParser):
    def __init__(self, root, page):
        super().__init__(convert_charrefs=True)
        self.root, self.page = root, page
        self.ids, self.errors, self.fragments = set(), [], []
        self.title, self.h1 = [], []
        self.in_title = self.in_h1 = False
        self.description = self.canonical = self.csp = ""

    def handle_starttag(self, tag, attrs):
        attrs = dict(attrs)
        ident = attrs.get("id")
        if ident:
            if ident in self.ids: self.errors.append("duplicate id: " + ident)
            self.ids.add(ident)
        if tag in {"script", "form", "iframe", "frame", "object", "embed"}:
            self.errors.append("forbidden element: " + tag)
        if tag == "img" and "alt" not in attrs: self.errors.append("image missing alt text")
        if any(name.lower().startswith("on") for name in attrs): self.errors.append("inline event handler")
        if tag == "html" and not attrs.get("lang"): self.errors.append("html lang attribute missing")
        if tag == "title": self.in_title = True
        if tag == "h1": self.in_h1 = True
        if tag == "meta":
            if attrs.get("name", "").lower() == "description": self.description = attrs.get("content", "")
            if attrs.get("http-equiv", "").lower() == "content-security-policy": self.csp = attrs.get("content", "")
        if tag == "link" and attrs.get("rel", "").lower() == "canonical":
            self.canonical = attrs.get("href", "")
        for name in ("href", "src"):
            value = attrs.get(name, "")
            if not value: continue
            if value.strip().lower().startswith(("javascript:", "data:")):
                self.errors.append("unsafe URL scheme: " + value); continue
            parsed = urlsplit(value)
            if parsed.scheme or parsed.netloc:
                if name == "src": self.errors.append("remote subresource: " + value)
                if parsed.netloc.lower() in {"github.com", "www.github.com"}:
                    parts = [p for p in parsed.path.split("/") if p]
                    if len(parts) >= 2 and parts[0].lower() == "matthewharcourtijc-oss" and parts[1].lower() not in ALLOWED_REPOS:
                        self.errors.append("link to non-allowlisted owner repository: " + value)
                continue
            try: target = local_target(self.root, self.page, value)
            except ValueError as exc:
                self.errors.append(str(exc)); continue
            if target is not None and not target.is_file():
                self.errors.append("missing local " + name + ": " + value)
            if name == "href" and parsed.fragment:
                self.fragments.append((target, unquote(parsed.fragment)))

    def handle_endtag(self, tag):
        if tag == "title": self.in_title = False
        elif tag == "h1": self.in_h1 = False

    def handle_data(self, data):
        if self.in_title: self.title.append(data)
        if self.in_h1: self.h1.append(data)


def validate(root=ROOT):
    root = root.resolve()
    errors, audits, ids_by_page = [], {}, {}
    actual = {p.name for p in root.glob("*.html")}
    expected_pages = set(PAGES) | {ERROR_PAGE}
    if actual != expected_pages:
        errors.append("HTML page set mismatch: expected " + repr(sorted(expected_pages)) + "; found " + repr(sorted(actual)))
    for name in PAGES + (ERROR_PAGE,):
        page = root / name
        if not page.is_file():
            errors.append("missing page: " + name); continue
        source = page.read_text(encoding="utf-8")
        for tag in ("html", "head", "body", "main", "header", "footer"):
            if len(re.findall(r"<" + tag + r"\\b", source, re.I)) != 1:
                errors.append(name + ": expected exactly one opening " + tag + " element")
            if len(re.findall(r"</" + tag + r">", source, re.I)) != 1:
                errors.append(name + ": expected exactly one closing " + tag + " element")
        if re.search(r"</html>\\s*\\S", source, re.I):
            errors.append(name + ": content found after closing html element")
        audit = PageAudit(root, page)
        try: audit.feed(source); audit.close()
        except Exception as exc:
            errors.append(name + ": HTML parse error: " + str(exc)); continue
        audits[name] = audit
        ids_by_page[page.resolve()] = audit.ids
        errors.extend(name + ": " + item for item in audit.errors)
        if not "".join(audit.title).strip(): errors.append(name + ": missing title")
        if not "".join(audit.h1).strip(): errors.append(name + ": missing h1")
        if not audit.description: errors.append(name + ": missing meta description")
        if 'href="favicon.svg"' not in source: errors.append(name + ": missing local SVG favicon")
        if name == ERROR_PAGE and not re.search(r"<meta\s+name=['\"]robots['\"]\s+content=['\"]noindex,follow['\"]", source, re.I):
            errors.append(name + ": custom 404 must be marked noindex,follow")
        expected_canonical = BASE_URL if name == "index.html" else BASE_URL + name
        if audit.canonical != expected_canonical: errors.append(name + ": canonical URL mismatch")
        for directive in CSP:
            if directive not in audit.csp: errors.append(name + ": CSP missing " + directive)
        lowered = source.lower()
        if ".md" in lowered: errors.append(name + ": Markdown source link found")
        for stale in ("uplink", "cyber operations simulation"):
            if stale in lowered: errors.append(name + ": stale project identity: " + stale)
        for private in PRIVATE_MARKERS:
            if private in lowered: errors.append(name + ": private programme name exposed: " + private)
    for name, audit in audits.items():
        for target, fragment in audit.fragments:
            if target is not None and target.resolve() in ids_by_page and fragment not in ids_by_page[target.resolve()]:
                errors.append(name + ": broken fragment #" + fragment)
    css = root / "assets/site.css"
    if not css.is_file(): errors.append("missing assets/site.css")
    else:
        content = css.read_text(encoding="utf-8").lower()
        if "url(" in content or "@import" in content or "http://" in content or "https://" in content:
            errors.append("CSS contains remote resources or URL imports")
    for name in ("robots.txt", "sitemap.xml", "favicon.svg", "SECURITY.md", "COPYRIGHT-NOTICE.md", "BRAND-STANDARD.md"):
        if not (root / name).is_file(): errors.append("missing required policy/source file: " + name)
    robots = root / "robots.txt"
    if robots.is_file() and "Sitemap: " + BASE_URL + "sitemap.xml" not in robots.read_text(encoding="utf-8"):
        errors.append("robots.txt does not advertise the canonical sitemap")
    sitemap = root / "sitemap.xml"
    if sitemap.is_file():
        try:
            ns = {"sm": "http://www.sitemaps.org/schemas/sitemap/0.9"}
            found = {node.text for node in ET.parse(sitemap).findall(".//sm:loc", ns)}
            expected = {BASE_URL + ("" if name == "index.html" else name) for name in PAGES}
            if found != expected: errors.append("sitemap URL set mismatch")
        except ET.ParseError as exc: errors.append("invalid sitemap XML: " + str(exc))
    for name in ("README.md", "SECURITY.md", "COPYRIGHT-NOTICE.md", "BRAND-STANDARD.md") + PAGES + (ERROR_PAGE,):
        path = root / name
        if path.is_file():
            text = path.read_text(encoding="utf-8")
            for pattern in SECRET_PATTERNS:
                if pattern.search(text): errors.append("possible credential material in " + name)
    status = root / "public-portfolio-status.json"
    if status.is_file():
        try:
            data = json.loads(status.read_text(encoding="utf-8"))
            if set(data.get("projects", {})) != {"rooks-field-companion", "harcom-cyclopedia"}:
                errors.append("public metadata scope is not the approved allowlist")
        except (ValueError, AttributeError) as exc: errors.append("invalid public metadata JSON: " + str(exc))
    if errors: return errors
    return [
        "PASS: all 13 public pages and the custom 404 have titles, headings, metadata and restrictive CSP",
        "PASS: unique IDs, local links, fragments, image alt text and local assets",
        "PASS: no scripts, forms, frames, embeds, inline handlers or remote subresources",
        "PASS: repository links stay within the approved public allowlist",
        "PASS: sitemap and robots.txt match the 13 canonical public pages; 404 is excluded",
        "PASS: legacy/private project names and common credential patterns absent",
    ]


if __name__ == "__main__":
    results = validate()
    for result in results: print(result)
    if any(not result.startswith("PASS:") for result in results): raise SystemExit(1)
