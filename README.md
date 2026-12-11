# FUNSTOCK site

Static company site for FUNSTOCK LIMITED（趣倉有限公司）, restyled to sit closer to the live site at funstock.org: navy, teal, and amber, a Hong Kong hero, and the public product photos. Thirty HTML pages: ten templates in Traditional Chinese, Simplified Chinese, and English. The RFQ form is the main call to action, not the voice of the whole page. No backend, no secrets, and no build step is required to serve the committed HTML.

Product photos, the Hong Kong still used on inner pages, and the wordmarks were copied from the public files on funstock.org (`/assets/img/electronics.webp`, `hardware.webp`, `fpc.webp`, `ecommerce.webp`, `/assets/video/funstock-intro-poster.webp`, and the two logo SVGs) after each URL returned the image. They are not new product photography. The homepage hero on `/`, `/zh-hans/`, and `/en/` is the original company intro: `assets/video/funstock-intro.mp4` with `assets/video/funstock-intro-poster.webp`, using `controls`, `playsinline`, and `preload="metadata"`. Case studies stay unpublished: `/cases/` is a short note, and the home page has no case grid. Specifications, certifications, MOQ, and lead times that are not listed are covered by one footnote, not a stamp on every card.

## Preview URLs

| Host | URL | When it works |
| --- | --- | --- |
| Custom domain | https://funstock.org/ | Live host. The committed `CNAME` is `funstock.org`. |

Canonical URLs, `hreflang`, `sitemap.xml`, Open Graph, and JSON-LD use `https://funstock.org`. Links inside the pages are relative, so the same files work at the project path and at the domain root.

## Locales and routes

| Page | Traditional (`lang=zh-Hant`) | Simplified (`/zh-hans/`, `lang=zh-Hans`) | English (`/en/`, `lang=en`) |
| --- | --- | --- | --- |
| Home | `/` | `/zh-hans/` | `/en/` |
| About | `/about/` | `/zh-hans/about/` | `/en/about/` |
| Consumer electronics | `/products/electronics/` | `/zh-hans/products/electronics/` | `/en/products/electronics/` |
| Hardware and locks | `/products/hardware/` | `/zh-hans/products/hardware/` | `/en/products/hardware/` |
| FPC | `/products/fpc/` | `/zh-hans/products/fpc/` | `/en/products/fpc/` |
| Ecommerce operations | `/ecommerce/` | `/zh-hans/ecommerce/` | `/en/ecommerce/` |
| Cases | `/cases/` | `/zh-hans/cases/` | `/en/cases/` |
| Contact / RFQ | `/contact/` | `/zh-hans/contact/` | `/en/contact/` |
| Thanks | `/thanks/` | `/zh-hans/thanks/` | `/en/thanks/` |
| Privacy | `/privacy/` | `/zh-hans/privacy/` | `/en/privacy/` |

`x-default` points at the Traditional URL of the same page.

## Directory

```
site.config.json              canonical host, empty form endpoint, GA placeholder
CNAME                         funstock.org
.nojekyll                     serve files as-is (no Jekyll)
robots.txt
sitemap.xml                   30 URLs plus xhtml hreflang alternates
index.html                    Traditional home
about/  products/  ecommerce/  cases/  contact/  thanks/  privacy/
zh-hans/                      Simplified mirror
en/                           English mirror
assets/css/site.css           shared stylesheet (no Tailwind runtime)
assets/js/config.js           generated from site.config.json
assets/js/site.js             menu, form, analytics and WhatsApp stubs
gas/Code.gs                   Apps Script source for the enquiry Sheet (not deployed)
gas/SETUP.md                  bind the Sheet, deploy, and revoke the web app
assets/img/*.webp             public photos from funstock.org, plus hero.webp
assets/video/funstock-intro.mp4
assets/video/funstock-intro-poster.webp
assets/logo-horizontal.svg
assets/logo-horizontal-white.svg
assets/favicon.svg
scripts/build.py              regenerates HTML, sitemap, robots, CNAME, config.js
scripts/content.py            locale bundle
scripts/content_zh_hant.py
scripts/content_zh_hans.py
scripts/content_en.py
scripts/check_static.py
scripts/check_crawl.py
scripts/check_browser.py
```

Styling is one shared stylesheet using the live site’s navy (`#0B2545`), teal (`#0E9F96`), and amber (`#F5A524`). Tailwind’s browser compiler is not loaded. Footer addresses follow the locale: Traditional on `/`, Simplified on `/zh-hans/`, and English on `/en/`, all for the same Tuen Mun street. The intro video is a smaller encode of the same public file.

## Relative links, and the one path setting

Every in-site `href` and `src` is built by `rel_dir()` and `rel_file()` in `scripts/build.py`. Nothing points at `href="/about/"`.

`site.config.json` has a separate `pathPrefix`. It is applied only to canonical, hreflang, sitemap, Open Graph, and JSON-LD URLs. It is not written into navigation links. The shipped value is empty, so those URLs sit at the root of `https://funstock.org`. `customDomain` / the `CNAME` file stays `funstock.org`.

## Local preview

From the repository root:

```bash
python3 -m http.server 8080
```

Open http://127.0.0.1:8080/ , http://127.0.0.1:8080/zh-hans/ , and http://127.0.0.1:8080/en/ .

## Add a page

1. Add the route id to `ROUTE_PATH` and `CRUMBS` in `scripts/build.py`. Add a nav item in each `scripts/content_*.py` `UI["nav"]` if it should appear in the menu.
2. Add the same page key, with a unique title and description, to all three content files. Wire a renderer in `Builder.render_page` if it is not one of the existing templates.
3. Rebuild and check:

```bash
python3 scripts/build.py
python3 scripts/check_static.py
python3 scripts/check_crawl.py
```

Commit the regenerated HTML. GitHub Pages serves those files; it does not run the generator.

## Enquiry form

`site.config.json` → `formEndpoint` is copied into `assets/js/config.js`. Leave it `""` until Funstockhk deploys the Apps Script web app and pastes that `/exec` URL. Empty is the unset state. Do not invent a URL. The Sheet id stays in Apps Script properties, not in this repo. See `gas/SETUP.md`.

While the endpoint is empty, a valid submit does not call `fetch` and does not open the thanks page. It stays on the form and shows that locale’s failure line. When an endpoint is set, `site.js` POSTs the JSON body as `text/plain` (so Apps Script does not need a CORS preflight). The button shows the sending label and `aria-busy`. The thanks page opens with `?status=sent` only after HTTP 2xx and `{"ok":true}`. A non-2xx response, a body that is not `{"ok":true}`, or an 8 second timeout stays on the form and shows the failure line for that language. The button is disabled on the first accepted submit so a double click does not send twice. A thanks URL opened by hand with `?status=sent` shows the same unsent state as `?status=preview`, because the sent heading is applied only after a submit in that browser tab.

| Field | Name | Required |
| --- | --- | --- |
| Name | `name` | yes |
| Company | `company` | yes |
| Country / region | `country` | yes |
| Email | `email` | yes |
| Category | `category` | yes (`electronics`, `hardware`, `fpc`, `ecommerce`) |
| Quantity range | `quantity_range` | yes (`sample`, `small`, `regular`, `bulk`, `unknown`) |
| Target market | `target_market` | yes |
| WhatsApp | `whatsapp` | no |
| WeChat | `wechat` | no |
| Certifications | `certifications` | no |
| Lead time | `lead_time` | no |
| Notes | `notes` | no |
| UTM source | `utm_source` | hidden, from `?utm_source=` |
| Landing page | `landing_page` | hidden |
| Opened-at time | `timestamp` | hidden |
| Language | `language` | hidden; `zh-Hant`, `zh-Hans`, or `en` |
| Honeypot | `website` | hidden; any value blocks submit |

Category links such as “Enquire about FPC” land on `contact/?category=fpc` and the matching option is selected. Validation blocks empty required fields and malformed emails. A submit in the first 3 seconds, or after the page has been open for more than 12 hours, is rejected. The honeypot is checked before the timer, so a filled honeypot never navigates and never calls `fetch`. The browser also sends `user_agent` from `navigator.userAgent`. It does not send an IP address. `gas/Code.gs` leaves `ip_hash` empty because a web app cannot read the visitor IP, and it rate-limits by email and by a deployment-wide counter instead of by IP.

## Analytics and WhatsApp

`gaMeasurementId` is the placeholder `G-XXXXXXXXXX`. `site.js` does not load `gtag.js` until that value is replaced with a real `G-` id. `form_submit` and `whatsapp_click` are pushed to `dataLayer` either way.

`whatsappE164` is empty. The WhatsApp control records `whatsapp_click` and tells the visitor to use email. When a number is set (digits and country code, no `+`), the same control opens `https://wa.me/`.

## What is intentionally not invented

Case studies are not on the site until the client supplies them. `/cases/` says they will be published then, and the home page does not show a case section. MOQ, lead times, and certification numbers are not filled in. Each product page and the home page carry one footnote: anything not listed is confirmed in writing with the RFQ.

The footer address on every page is exactly `香港新界屯門新平街2號`. Email is `Funstockhk@gmail.com`. The about page also shows the Tuen Mun Industrial Centre office line published on funstock.org. The 10+ / 100+ marketing counts from the old about page are not repeated here.

## Old HTML paths

GitHub Pages does not send a 301. These root files are static stand-ins: meta refresh, a canonical URL on the new page, `noindex`, and `location.replace` that keeps the query string. They are not in `sitemap.xml`.

| Old path | New page |
| --- | --- |
| `/products.html` | `/#catalog` |
| `/services.html` | `/` |
| `/process.html` | `/#paths` |
| `/about.html` | `/about/` |
| `/contact.html` | `/contact/` |
| `/ecommerce.html` | `/ecommerce/` |
| `/cases.html` | `/cases/` |

`/products.html` does not point at `/products/`. There is no `products/index.html`, and the product tiles on the homepage use `id="catalog"`. The two delivery paths had no id, so that section now uses `id="paths"`. `/index.html` is not a redirect file: GitHub Pages serves `index.html` as the homepage, and replacing it would remove the home page.

## GitHub Pages and DNS

`funstock.org` is the live custom domain. The committed `CNAME` file is `funstock.org`, and canonical metadata uses `https://funstock.org`. This repository does not change DNS, nameservers, MX, `_dmarc`, or Pages settings. Do not add another hostname redirect site, and do not delete existing DNS records from here.

## What is published

`scripts/publish_site.py` copies the site into `_site` and leaves out `README.md` and `scripts/`. Those files stay in this repository. `.github/workflows/pages.yml` can deploy that directory with GitHub Actions.

Merging this change does not by itself stop GitHub Pages from serving the repository root. Pages still publishes `README.md` and `scripts/check_static.py` until a repository admin sets Settings, Pages, Build and deployment, Source to GitHub Actions. That setting is not changed here, and DNS is not changed. After both the merge and that setting, `/README.md` and `/scripts/check_static.py` are absent from the published site.

## Rollback

- Revert the merge commit on `main`. Pages republishes the branch tip after the next build.
- To take the site offline: Settings → Pages → source **None**. That is a console change, not a commit in this repository.

## Checks

```bash
python3 scripts/check_static.py
python3 scripts/check_crawl.py
python3 -m pip install playwright
python3 scripts/check_browser.py
```

Browser checks need Google Chrome. Lighthouse, mobile, against a local server:

```bash
python3 -m http.server 8080
npx --yes lighthouse http://127.0.0.1:8080/ \
  --chrome-flags="--headless=new --no-sandbox --disable-dev-shm-usage" \
  --only-categories=performance,accessibility \
  --form-factor=mobile \
  --output=json --output-path=/tmp/lh-home.json
```

Repeat for `/contact/`, `/products/electronics/`, `/cases/`, `/en/`, and `/zh-hans/`. Run the same command against the live Pages URL after DNS, because a localhost lab score is not the public deployment. Results from this working tree are in `ACCEPTANCE.md`.
