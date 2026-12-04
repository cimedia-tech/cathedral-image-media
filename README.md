# Cathedral Image Media — website

Marketing-agency site for Cathedral Image Media. Five pages, hand-authored HTML and CSS,
no framework and no build step. Deployed on Vercel, versioned on GitHub.

Live: https://cathedral-image-media.vercel.app

## Local development

```bash
python -m http.server 8123          # then open http://127.0.0.1:8123
```

The `/api/intake` function only runs on Vercel (`vercel dev` if you need it locally).

## Checks before every push

```bash
python scripts/lint_copy.py     # banned phrases + em-dash budget
python scripts/check_site.py    # links, alt text, SEO tags, verify tag
```

Both must pass. `check_site.py` exits non-zero on a broken internal link, a missing
`alt`, a duplicate `<title>`, or a missing Pinterest verify tag.

## Deploy

```bash
vercel --prod
```

`vercel.json` sets `cleanUrls` (so `/services` serves `services/index.html`), security
headers, and immutable caching for `/assets`.

## Wiring the enquiry form to an inbox

The form posts JSON to `/api/intake`. That function forwards to whichever of these is
configured, in order:

1. **Resend** — set `RESEND_API_KEY`, `INTAKE_EMAIL` (where enquiries land) and optionally
   `INTAKE_FROM` (a verified sender). Replies go straight back to the enquirer.
2. **Any webhook** — set `INTAKE_WEBHOOK_URL` to a Formspree form URL, a Google Apps Script,
   a Zapier catch hook, or your own endpoint. It receives the lead as JSON.

Set them with:

```bash
vercel env add INTAKE_WEBHOOK_URL production
```

Until one is set the function answers `503`, and the form falls back to a pre-filled email
to `cimediamarketing@gmail.com`. That fallback is deliberate: it never claims a submission
was delivered when it was not.

## Adding photography

There is no image library in this repo yet. The design carries itself with type and the
arch motif, so nothing looks unfinished. When the first shoot lands:

- put files in `assets/img/`, export at 1600px (hero) and 1200px (cards), JPEG q80
- add `width`/`height` attributes and `alt` text to every `<img>`
- replace the hero `.portal` block in `index.html` with the hero photograph, keeping the
  text in the calm third of the frame
- add `/work` once there is client work you have permission to publish

## Editing copy

Follow `../../CONTENT-STANDARDS.md`: no banned phrases, one idea per section, numbers with
a source, no invented testimonials or client counts. `lint_copy.py` enforces the word list.

## Claiming the site on Pinterest

`index.html` carries `<meta name="p:domain_verify" content="PIN_PINTEREST_TAG">`.
Pinterest will not verify the `*.vercel.app` host (you must own the domain). When the
branded domain is bought: add it to the Vercel project, paste Pinterest's real tag over
`PIN_PINTEREST_TAG`, replace the canonical/OG URLs (`cathedral-image-media.vercel.app`)
across the pages and in `sitemap.xml`/`robots.txt`, deploy, then claim.

## Structure

```
index.html            home
services/index.html   five services
approach/index.html   method and terms
about/index.html      studio, principles
contact/index.html    enquiry form
privacy/index.html    privacy note
404.html              not found
api/intake.js         serverless intake handler (zero dependencies)
assets/css/           tokens.css (foundations) + layout.css (components)
assets/js/site.js     nav, reveal, form
assets/fonts/         Fraunces + Newsreader, self-hosted variable woff2 (OFL)
scripts/              lint_copy.py, check_site.py, og-template.html
```
