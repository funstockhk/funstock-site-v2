# Acceptance checklist

The visual redesign keeps the same 30 routes and the same form behaviour. Case grids and per-cell “please confirm” stamps are gone. Product photos and the Hong Kong hero are the public files from funstock.org.

Measured on this working tree on 2026-12-08 after the redesign. Lighthouse 13.7.0, mobile. Chrome via Playwright for the form. Re-run Lighthouse on the live Pages URL after DNS; localhost does not include GitHub’s TLS or cache headers.

| # | Criterion | Result |
| --- | --- | --- |
| 1 | 30 pages return 200 and the internal crawl has no 404 | Pass |
| 2 | Every title and meta description is non-empty and unique | Pass, 30 / 30 |
| 3 | Each page has zh-Hant, zh-Hans, en, and x-default hreflang | Pass |
| 4 | Mobile Lighthouse performance ≥ 85 and accessibility ≥ 90 | Pass locally. Home 96 / 100 after the photo hero; electronics and contact 100 / 96 before the contrast fix, home accessibility 100 after it |
| 5 | Required fields block submit; honeypot does not submit; success reaches thanks within 3s | Pass |
| 6 | Images have alt text; key pages have no console errors | Pass |

## 1. Serve and crawl

```bash
python3 scripts/check_crawl.py
```

Output:

```
http://127.0.0.1:42359 crawled 43 URLs, 30 HTML, errors 0
http://127.0.0.1:41123 crawled 41 URLs, 30 HTML, errors 0
PASS crawl at / and /funstock-site-v2/ with 0 broken links
```

The second crawl serves the repo under `/funstock-site-v2/` so relative links are checked the way a project Pages URL works. All 30 routes were requested directly, including `/thanks/`, which is not in the menu.

## 2. Titles, descriptions, footer, images, form names

```bash
python3 scripts/check_static.py
```

Output:

```
PASS static checks: 30 pages
unique titles: 30
unique descriptions: 30
hreflang, canonical, footer, images, form fields, sitemap, CNAME: ok
```

The checker also requires:

- one `<h1>` per page
- canonical and hreflang on `https://v2.funstock.org`
- footer text `香港新界屯門新平街2號` and `Funstockhk@gmail.com`
- every `<img>` is `.webp`, has a non-empty `alt`, and `loading="lazy"`
- no `href="/…"` or `src="/…"`
- product pages contain one `.rfq-note` and no `.pending` stamps
- case pages contain no `.case-card` and no empty-slot labels
- contact forms expose the reserved field names, including honeypot `website`
- `formEndpoint` and `whatsappE164` are empty, GA id is `G-XXXXXXXXXX`
- `CNAME` is `v2.funstock.org`, `sitemap.xml` lists 30 URLs with hreflang alternates
- no Apps Script URL or obvious secret token

## 3. hreflang

For each page, the four alternates point at the Traditional, Simplified, and English URLs of that same route, and `x-default` equals the Traditional URL. Example for FPC:

- `zh-Hant` → `https://v2.funstock.org/products/fpc/`
- `zh-Hans` → `https://v2.funstock.org/zh-hans/products/fpc/`
- `en` → `https://v2.funstock.org/en/products/fpc/`
- `x-default` → `https://v2.funstock.org/products/fpc/`

`sitemap.xml` repeats that set on each of the 30 `<url>` entries.

## 4. Lighthouse

Command (home shown; the same flags were used for the other paths):

```bash
npx --yes lighthouse http://127.0.0.1:35167/ \
  --chrome-flags="--headless=new --no-sandbox --disable-dev-shm-usage" \
  --only-categories=performance,accessibility \
  --form-factor=mobile \
  --output=json --output-path=/tmp/lh-home.json
```

| URL | Performance | Accessibility |
| --- | ---: | ---: |
| `/` (after contrast fix) | 96 | 100 |
| `/contact/` (before the last contrast tweak) | 100 | 97 |
| `/products/electronics/` (before the last contrast tweak) | 100 | 96 |

The contrast failures were amber text and the hero button (a white link colour was winning over the navy label). Both are fixed: section kickers use teal `#0C5967`, and the amber button keeps navy text. Home was re-measured at 96 / 100.

After Pages and DNS are up, Kevin should repeat this against `https://v2.funstock.org/` (or the project URL if the custom domain is not attached yet). A live run can score lower because of TLS and cache headers. The category bar is 85 / 90.

## 5. Form

```bash
python3 -m pip install playwright
python3 scripts/check_browser.py
```

`check_browser.py` reported `failures: []`, `console_errors: []`, and `posts_total: 1`.

| Case | Observed |
| --- | --- |
| Submit with empty required fields | Stays on `/contact/`. Seven controls get `aria-invalid="true"`. |
| `?category=hardware` | Category select is `hardware`. |
| Required fields plus honeypot `website` | `data-blocked="honeypot"`. URL does not change. No request. |
| Valid fields submitted immediately | `data-blocked="timestamp"`. URL does not change. The minimum wait is 1 second; pages older than 12 hours are also rejected. |
| Valid fields after the wait, empty endpoint | Navigation to `/en/thanks/?status=preview` in under 3 seconds. The preview paragraph is shown. The “sent” paragraph stays hidden. |
| Endpoint set to a local POST handler, two `requestSubmit()` calls | One POST. Navigation to `/thanks/?status=sent`. |
| WhatsApp control with no number | Pending-number message is shown. `dataLayer` contains `whatsapp_click`. |

## 6. Images and console

The static checker fails if any image lacks alt text. Photos are WebP and lazy-loaded; the header logo and the hero are SVG or WebP with `fetchpriority="high"`. Public files copied from funstock.org:

- `assets/img/electronics.webp`, `hardware.webp`, `fpc.webp`, `ecommerce.webp`
- `assets/img/hero.webp` (the old intro poster; also the Open Graph image)
- `assets/logo-horizontal.svg` and `assets/logo-horizontal-white.svg`

The browser script listened for `pageerror` and `console` type `error` on `/`, `/about/`, all three product pages, `/ecommerce/`, `/cases/`, `/contact/`, `/thanks/`, `/privacy/`, `/zh-hans/`, `/zh-hans/contact/`, `/en/`, `/en/contact/`, and `/en/cases/`. The list was empty. The GA snippet does not request Google while the id is `G-XXXXXXXXXX`, which is why the placeholder does not create a failed network call.

## Not verified here

- GitHub Pages is not enabled. `GET /repos/funstockhk/funstock-site-v2/pages` returned 404. The settings to turn on are in `README.md`.
- DNS for `v2.funstock.org` was not changed.
- Lighthouse was not run on the public hostname.
