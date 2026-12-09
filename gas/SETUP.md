# Enquiry sheet (Google Apps Script)

Source only. Nothing in this folder is deployed by the site build. The live
`formEndpoint` in `site.config.json` stays empty until Funstockhk deploys the
web app and pastes its `/exec` URL.

Account: `Funstockhk@gmail.com` only. The Sheet and the script both have to
live in that Google account. This does not create a new cloud account and it
does not use a paid Google plan.

## What the script can and cannot see

Google Apps Script web apps do not receive the visitor IP, and they do not
receive the HTTP `User-Agent` header. `ip_hash` is therefore always blank.
A per-IP limit of 5 posts an hour cannot be done.

What is implemented instead, in Script Properties under `FUNSTOCK_RATE`:

- 5 accepted posts per hour for the same normalized email (the address is
  hashed into the property key; the hash is not an IP hash)
- 60 accepted posts per hour for the whole deployment

A post refused for the honeypot, the page-load timestamp, or missing fields
does not append a row and does not consume the counter. The page-load check
compares the browser-supplied timestamp with the script clock. A browser can
lie about that timestamp. A client clock more than a few minutes off can also
make a real submit fail; the page then shows the failure line and the visitor
can email `Funstockhk@gmail.com`.

`user_agent` is copied from the JSON body (`navigator.userAgent`). It is not
read from an HTTP header.

`doPost` cannot choose a non-200 status. Refusals still leave the HTTP status
at 200 and return `{"ok":false}` with no new row. The site redirects to
`thanks/?status=sent` only after HTTP 2xx and `{"ok":true}`.

If the script appends a row and the HTTP response takes longer than 8 seconds,
the browser shows the failure line and stays on the form. The row can already
be on the Sheet. A retry can append a second row. This repository does not
add a second dedupe key.

## Field to Sheet header

One spreadsheet, one tab. `setupSheet` writes this header row only when the
tab is empty. Submit time is Asia/Hong_Kong `yyyy-MM-dd HH:mm:ss` from the
script clock, not the browser timestamp.

| Sheet header | Form / source | Notes |
| --- | --- | --- |
| `submit_time` | script clock | Hong Kong time. Not the browser field. |
| `ip_hash` | none | Always empty. Visitor IP is not available. |
| `language` | hidden `language` | `zh-Hant`, `zh-Hans`, or `en` from the page. |
| `name` | `name` | Required. |
| `company` | `company` | Required. |
| `country` | `country` | Required. |
| `email` | `email` | Required. Also the rate-limit key. |
| `category` | `category` | Required. |
| `quantity_range` | `quantity_range` | Required. |
| `target_market` | `target_market` | Required. |
| `whatsapp` | `whatsapp` | Optional. |
| `wechat` | `wechat` | Optional. |
| `certifications` | `certifications` | Optional. |
| `lead_time` | `lead_time` | Optional. |
| `notes` | `notes` | Optional. |
| `utm_source` | `utm_source` | Hidden. From `?utm_source=`. |
| `source_page` | `landing_page` | Page URL without the hash. |
| `page_loaded_at` | `timestamp` | Browser page-load time in epoch milliseconds. |
| `user_agent` | JSON `user_agent` | Browser-supplied. Not an HTTP header. |
| `honeypot_website` | `website` | Stored only when empty. A filled honeypot is dropped. |

## Bind the Sheet

1. Sign in to Google as `Funstockhk@gmail.com`.
2. Create one Google Sheet. Leave a single tab. Copy the id from
   `https://docs.google.com/spreadsheets/d/<id>/edit`.
3. Extensions → Apps Script. Replace the default file with `gas/Code.gs`.
4. Project Settings → Script properties:
   - `SPREADSHEET_ID` = the id from step 2
   - `SHEET_NAME` = optional. Leave it unset to use the only tab. Set it only
     when that tab's name is not the first sheet.
5. Select `setupSheet` and run it. Approve the Sheet scope for this account.
   The empty tab gains the header row above. Running it again does not add a
   second header row.
6. Deploy → New deployment → type Web app.
   - Execute as: Me (`Funstockhk@gmail.com`)
   - Who has access: Anyone
7. Copy the Web App URL that ends in `/exec`.
8. Put that exact URL in `site.config.json` as `formEndpoint`, then run
   `python3 scripts/build.py`. Commit the regenerated `assets/js/config.js`.
   Do not invent a URL, and do not put the Sheet id in the site repo.

The browser posts `text/plain;charset=utf-8` so the request is a simple CORS
request. `application/json` makes the browser send a preflight, which this
web app does not answer.

## Revoke a deployment

1. Open the same Apps Script project as `Funstockhk@gmail.com`.
2. Deploy → Manage deployments.
3. Open the active web app deployment and remove it (archive, then delete).
   The `/exec` URL stops accepting posts. Already written Sheet rows stay.
4. Clear `formEndpoint` in `site.config.json`, run `python3 scripts/build.py`,
   and publish that config. An empty endpoint keeps the current safe behaviour:
   the form does not call `fetch` and does not open `thanks/?status=sent`.
5. Optional, if the script should lose Sheet access as well: Google Account →
   Security → Third-party access, and remove the Apps Script project. That is
   an account setting, not a git change.
