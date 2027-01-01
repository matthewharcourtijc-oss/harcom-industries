# HARCOM Industries — public website

**Live site:** https://matthewharcourtijc-oss.github.io/harcom-industries/

This repository contains the deliberately limited, public-facing HARCOM Industries website. It is not the source repository for HARCOM products or internal engineering systems.

## Public portfolio

The site lists approved public products and carefully limited high-level development programmes. Internal project names and private implementation details are not published. The controlled refresh workflow queries only these explicitly allowlisted public repositories:

- **Rook’s Field Companion** — its latest stable GitHub release is included in controlled metadata snapshots; diagnostic prereleases are excluded.
- **HARCOM Cyclopedia** — its public repository status is included in controlled metadata snapshots.
- **BLACK CIRCUIT** — HARCOM’s flagship original fictional cyber strategy and learning experience in development; progress claims remain manually approved.
- Other programmes are described at a high level only. Private repository content is never queried by the website workflow.

The controlled refresh workflow is manual-only while the GitHub Actions allowance is protected. It reads only the two allowlisted public repositories and creates a machine-readable status snapshot; it does not infer completion percentages or claim that repository activity proves product completion. The publication workflow stages an explicit allowlist of website files rather than uploading the repository root. Scheduled runs remain disabled until Actions capacity is restored and explicitly re-authorised.

## Public-data rule

Treat every file, commit, branch, pull request, workflow log and revision in this repository as public and copyable. GitHub Pages publishes the website to the internet. Making a repository private on GitHub Free would automatically unpublish its Pages site, so this repository remains public only as a minimal presentation layer.

**Never place any of the following here:**
- application source, private project archives or internal design documents;
- credentials, API keys, access tokens, signing keys, recovery phrases or certificates;
- customer, employee, personal, financial, location or operational records;
- unreleased artwork, product plans, vulnerability details or security architecture;
- backups, exports, databases, private logs or device identifiers.

Private product repositories and working files must remain in access-controlled private storage. The public website should disclose only information approved for publication.

## Website security

- A lightweight static multi-page site; no JavaScript, login, form, analytics, advertising, tracking code or third-party hosted fonts.
- Only the official HARCOM logo is loaded as a local image. Shared styling is served from the site's own assets.
- A restrictive Content Security Policy blocks scripts, page-initiated network connections, external frames, media, forms and external resource loading. The meta policy does not provide an HTTP-header-level frame-ancestors control.
- No visitor-submitted data is intentionally collected by this page. GitHub states that GitHub Pages logs visitor IP addresses for security purposes; this is controlled by the hosting provider.
- Security policy: [security-policy.html](security-policy.html).
- Rights notice: [copyright.html](copyright.html).

The public site contains thirteen approved, indexable HTML pages plus a branded 404 page. The 404 page is included in the publication artifact but deliberately excluded from the sitemap and marked noindex. The policy pages are standalone static HTML so they work consistently in both branch-based and artifact-based GitHub Pages deployments. The browser policy is defence in depth, not a guarantee against every attack. GitHub Pages controls response headers and hosting infrastructure; a meta-delivered CSP cannot provide every header-level protection.

## Ownership and licences

No general open-source licence is granted for HARCOM original material in this repository. Rights apply only to the extent held by the relevant human creator or lawful rights holder. Third-party materials remain subject to their own licences and terms. See [COPYRIGHT-NOTICE.md](COPYRIGHT-NOTICE.md).

## Release discipline

- Publish only approved, high-level information.
- Do not publish private project names or implementation details merely to make the portfolio look fuller.
- Do not describe unreleased work as live.
- Do not describe browser-local storage as encrypted.
- A static check is not a runtime test, device acceptance test or independent security audit.
- Review every file and diff before merging to `main`.

**Operating standard:** Human authority. Minimum exposure. Reliability first. Evidence before claims.

© 2027 HARCOM Industries. All rights reserved, subject to the rights and qualifications described in the copyright notice.
