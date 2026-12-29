<p align="center">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="https://raw.githubusercontent.com/Institut-du-Numerique-Responsable/.github/main/profile/assets/inr-logo-horizontal-blanc.svg">
    <img src="https://raw.githubusercontent.com/Institut-du-Numerique-Responsable/.github/main/profile/assets/inr-logo-horizontal-couleur.svg" alt="Institut du Numérique Responsable" width="300">
  </picture>
</p>

# ISIT Europe — Website

Homepage of the **European network of Institutes for Sustainable IT**.

The network brings together three non-profit organisations working to reduce the environmental and social footprint of digital technology:

- 🇧🇪 [ISIT Belgium](https://isit-be.org)
- 🇫🇷 [INR France](https://institutnr.org)
- 🇨🇭 [ISIT Switzerland](https://isit-ch.org)

## Languages

Available in five languages — root is English (default for `x-default`):

| Language | URL | `hreflang` |
| --- | --- | --- |
| 🇬🇧 English | <https://isit-europe.org/> | `en` |
| 🇫🇷 Français | <https://isit-europe.org/fr/> | `fr` |
| 🇩🇪 Deutsch | <https://isit-europe.org/de/> | `de` |
| 🇮🇹 Italiano | <https://isit-europe.org/it/> | `it` |
| 🇪🇸 Español | <https://isit-europe.org/es/> | `es` |

Each translation lives in its own subdirectory with full `hreflang` cross-references, localised Open Graph / Twitter Card / JSON-LD metadata, and an in-page language switcher (`.langs`).

### Automatic language redirect

Requests to `/` are redirected (`302`) to the matching language subdirectory based on the browser `Accept-Language` header — no IP geolocation, no cookies. Search-engine crawlers are excluded from the redirect so every language URL is indexed independently. The `Vary: Accept-Language` response header tells shared caches to vary by language. Users can always override the choice via the switcher — the "EN" link points to `/?lang=en`, a query-string flag `.htaccess` checks before the `Accept-Language` rules, so a non-English browser clicking it isn't bounced straight back to its own language.

## Project structure

- Root: English pages. `fr/`, `de/`, `it/`, `es/`: the same six pages in each language (home, about, legal notices, cookies, accessibility statement, eco-design). Some file names are translated.
- `css/site.css`: the only stylesheet. `js/matomo.js`: cookieless analytics loader.
- `fonts/`: Open Sans, one variable font file per character set (weights 400 to 800).
- `logos-resized/`: homepage partner logos (AVIF, WebP, PNG). `medias/`: favicon, social sharing image and the logo declared in the structured data.
- `.htaccess`: HTTPS, language redirect, security headers, cache, compression.
- `sitemap.xml`, `robots.txt`, `llms.txt`: search engines and AI crawlers.
- `.github/check_site.py`: checks links, anchors, `hreflang`, sitemap and JSON-LD. It runs on every pull request; run it locally with `python3 .github/check_site.py`.

## Technical choices

### Architecture
- **Static HTML** — no CMS, no build step, no server-side runtime
- **JavaScript kept minimal and external** — no framework; the only script in this repository is `js/matomo.js`, a same-origin file that loads two scripts from the Matomo server, never inline (required by the CSP below)
- **Self-hosted fonts** — Open Sans served locally, no request to Google Fonts (GDPR)
- **Zero cookies** — Matomo runs in `disableCookies` mode; no cookie of any kind is set, no third-party tracker beyond the self-hosted Matomo instance
- **Preloaded critical fonts** — `<link rel="preload" as="font" crossorigin>` for LCP

### Security headers (`.htaccess`)
- `Strict-Transport-Security` (HSTS, 2 years, includeSubDomains, preload)
- `Content-Security-Policy` — `default-src 'self'`, `script-src 'self' https://analytic.institutnr.org:8443`, `connect-src 'self' https://analytic.institutnr.org:8443`, `object-src 'none'`, `frame-ancestors 'none'`, `base-uri 'self'`, `form-action 'self'`, `upgrade-insecure-requests`. All scripts must be external same-origin files (or the explicitly allow-listed Matomo host) — inline `<script>` blocks are blocked and will silently fail; this bit the team once already (Matomo was dead in production until the policy was relaxed from `script-src 'none'`), watch for it when adding new scripts.
- `X-Frame-Options: DENY`
- `X-Content-Type-Options: nosniff`
- `Referrer-Policy: strict-origin-when-cross-origin`
- `Permissions-Policy` — geolocation, microphone, camera, payment, usb, interest-cohort all disabled
- `Cross-Origin-Opener-Policy: same-origin`
- `Cross-Origin-Resource-Policy: same-origin`
- `Cross-Origin-Embedder-Policy: credentialless`: keep this value. `require-corp` blocks the Matomo scripts, which the analytics server sends without a CORP header.
- `X-Powered-By` and `Server` headers stripped

### Performance
- HTTP/HTTPS redirect (`301`)
- gzip + brotli compression
- 1-year `immutable` cache on PNG, CSS, woff2
- Pages load `css/site.css?v=N`: raise `N` in every page whenever the stylesheet changes, otherwise returning visitors keep the cached copy
- HTML served `no-cache, must-revalidate`
- Images: `width` / `height` attributes (no CLS), `fetchpriority="high"`, `decoding="async"`
- PNG logos quantised to 128 colours, ~7-25 KB each

### Mobile
- `viewport` with `width=device-width, initial-scale=1.0`
- `font-size: 16px` to suppress iOS form zoom
- `-webkit-text-size-adjust: 100%`
- `touch-action: manipulation` (no 300 ms tap delay)
- Touch targets ≥ 44 px on every interactive element (logos, language switcher)
- Responsive flex layout, breakpoint at 50rem (800 px)

### SEO
- Canonical URL on every page
- `hreflang` alternates (`en`, `fr`, `de`, `it`, `es`, `x-default`) on every page **and** in `sitemap.xml`
- Open Graph + Twitter Card with localised `og:locale`
- Schema.org JSON-LD (`Organization` for homepages, `WebPage` for legal pages)
- One `<h1>` per page, meta description 120–160 chars, title ≤ 70 chars
- [`llms.txt`](./llms.txt) at the site root gives AI/LLM crawlers (GPTBot, ClaudeBot, PerplexityBot, Google-Extended…) a compact, structured summary of the network and its pages — none of them are blocked in `robots.txt`

### GDPR
- No personal data collected, no form, no cookie; the only external requests go to our own Matomo server
- Privacy policy translated into five languages, with the full GDPR rights enumeration (access, rectification, erasure, restriction, portability, objection)
- Dedicated DPO contact (`dpo@institutnr.org`)
- CNIL (French data-protection authority) reference

## Deployment

This site is a static HTML project. Deploy to any web server or static hosting platform (Apache, Nginx, GitHub Pages, Netlify, etc.).

For **Apache** (recommended): the `.htaccess` file handles HTTPS redirection, security headers, compression, caching and Accept-Language auto-redirect. Required modules: `mod_rewrite`, `mod_headers`, `mod_expires`, `mod_deflate` (and optionally `mod_brotli`).

For **Nginx / GitHub Pages / Netlify**: port the `.htaccess` directives to the corresponding configuration mechanism (Nginx `server` block, Netlify `_headers` + `_redirects`).

## Legal notices

Each language ships its own legal-notices page:

- [EN](./legal-notices.html) — [FR](./fr/legal-notices.html) — [DE](./de/legal-notices.html) — [IT](./it/legal-notices.html) — [ES](./es/legal-notices.html)

## Accessibility

Target: WCAG 2.1 level AA. Current status is **partial conformance**, based on an internal manual review (semantic structure, colour contrast, keyboard navigation, alt text, focus visibility) — not a formal third-party RGAA audit against the full 106-criteria grid, so no compliance percentage is claimed.

- [EN](./accessibility-declaration.html) — [FR](./fr/declaration-accessibilite.html) *(full RGAA structure incl. Défenseur des droits recourse)* — [DE](./de/barrierefreiheitserklaerung.html) — [IT](./it/dichiarazione-di-accessibilita.html) — [ES](./es/declaracion-de-accesibilidad.html)

## Eco-design

[`ecodesign.html`](./ecodesign.html) and its four translations publish the results of an audit run with [nr-analysis-cli](https://github.com/Institut-du-Numerique-Responsable/nr-analysis-cli). After a change to the layout, assets or server configuration, run the audit again and update the figures, the tool version and the date in all five languages.

## Contributing

Contributions are welcome, **via pull request only** — direct pushes to `main` are not accepted. See [CONTRIBUTING.md](./CONTRIBUTING.md) for the full workflow: fork, branch, follow the project's code standards, sign your commits (Developer Certificate of Origin), then open a PR.

## Licence

© ISIT Europe — Institut du Numérique Responsable (INR France), ISIT Belgium, ISIT Switzerland.

Licensed under the EUPL 1.2 (European Union Public Licence): see [LICENSE](./LICENSE). The licence does not cover the names, logos and trademarks of the member organisations. The Open Sans font keeps its own licence, the SIL Open Font License 1.1.
