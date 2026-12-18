# Security policy

## Scope

This repository is the public presentation website only. It is intentionally kept small and contains no product source code, customer portal, account system or confidential data store.

## Reporting a concern

Do not publish passwords, access tokens, personal information, exploit instructions or sensitive evidence in a public issue or pull request.

Use GitHub's private vulnerability reporting facility for this repository if it is enabled. If it is not available, contact the repository owner privately through the GitHub profile. Include only the minimum information needed to identify the concern. Do not test against systems you do not own or have explicit permission to assess.

## Non-negotiable handling rules

- Never commit secrets, private keys, certificates, recovery phrases, API tokens or credentials.
- Never commit private application source, internal project archives, customer records, personal data, device identifiers or unreleased assets.
- Treat all branches, commits, pull requests, workflow logs and historical revisions as public.
- If a secret is exposed, revoke or rotate it immediately. Removing the file from the latest revision does not make the credential safe and does not erase Git history.
- If personal information is exposed, stop further publication and assess the affected copies and history; do not assume a new commit removes earlier exposure.
- Keep private products and engineering in separate private repositories with least-privilege access and multi-factor authentication.
- Review workflow permissions, third-party actions and every public diff before merging.
- Keep the main branch protected against force pushes and deletion, and require a pull request plus passing validation where the account settings permit it.

## Website controls

The page is static and has no JavaScript, forms, login, analytics or third-party resource dependencies. Its meta-delivered Content Security Policy blocks scripts, page-initiated network connections, forms, outbound frames, objects, media and remote assets. Because GitHub Pages does not expose custom response headers through this repository, the meta policy cannot set frame-ancestors or provide every header-level clickjacking defence. GitHub Pages controls the HTTP response headers and visitor-IP logging; this repository cannot override the hosting provider's infrastructure.

## Incident response

1. Preserve the relevant commit, URL and timestamp without reposting sensitive content.
2. Revoke/rotate exposed credentials first; assume a copied secret remains compromised.
3. Remove the exposed material from the current public tree.
4. Assess Git history, forks, caches, workflow logs and published artifacts. History rewriting or cache removal may be required, but does not guarantee that copies disappear.
5. Review the cause and add a prevention check before resuming publication.

Security claims are limited to controls that have actually been implemented and verified. This policy is not a certification or guarantee of security.
