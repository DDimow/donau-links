# CLAUDE.md – Donau Links

Static link-in-bio page for Deutsch-Bulgarische Gesellschaft „Donau“ NRW e.V. Hosted on GitHub Pages; target domain links.donau-nrw.de.

## Architecture
- No build step, no frameworks, no npm. Plain `index.html` + `css/styles.css` + `js/app.js`.
- All content lives in `data/links.json`. `js/app.js` fetches it, filters (`active`, `publishFrom`, `expiresAt`), sorts by `order`, renders with DOM APIs.
- Only third-party code: `js/vendor/qrcode.js` (qrcode-generator 1.4.4, MIT). Do not add CDNs, web fonts, analytics or embeds.
- Icons: `assets/icons/sprite.svg` symbols, used via `<use href="assets/icons/sprite.svg#id">`. When adding an icon, also add it to the `icon` enum in `data/links.schema.json` and the list in README.
- All paths are relative, so the page works both at `/<repo>/` (project Pages URL) and at the domain root.

## Rules
- Never put config data into `innerHTML`. Use `textContent`/attributes. URLs must pass `safeUrl` (https/mailto/tel only); images must be relative local paths.
- Never invent URLs. New links must come from the association or the official website; record them in `LINK_AUDIT.md`.
- No cookies, no third-party requests (a test enforces this). `localStorage` keys: `donau-lang`, `donau-theme` only.
- The inline theme script in `<head>` is allowed by a CSP hash. **If you change that script, recompute the hash** (sha256, base64, of the exact script text) and update the CSP `<meta>`.
- UI strings live in the `UI` object in `js/app.js` (de + bg). Content strings live in links.json.
- Keep `tests/validate_config.py` stdlib-only (it runs in CI and for board members).
- Accessibility target WCAG 2.2 AA: keep 44px targets, visible focus, `prefers-reduced-motion`, landmarks (axe test must stay green).

## Commands
- Serve: `python -m http.server 8000`
- Validate: `python tests/validate_config.py`
- Tests: `python -m pytest` (needs `pip install -r tests/requirements.txt` + `python -m playwright install chromium`)
- Link audit: `python tests/check_links.py`

## Do not
- Do not change DNS or the WordPress site www.donau-nrw.de.
- Do not commit a `CNAME` file until the board has approved and DNS is set up (see README §3).
