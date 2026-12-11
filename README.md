# ecologybalance.com

Static site served by GitHub Pages from `main` (custom domain in `CNAME`).

## Edit and build
- Page sources live in `_src/` (front matter at the top of each file, see `_build.py`).
- Guides go in `_src/guides/` with `layout: guide`; the home page, guide library, topic hubs, search index, sitemap and robots.txt are generated from them.
- Run `python3 -I _build.py`, then commit the generated HTML.
- Illustrations: `img/art/*.svg`. Social share images: `img/og/*.png` (1200x630, one per guide, named after the guide file).

## Forms
Forms are plain HTML. The LeadConnector (GHL) External Tracking script at the bottom of every page captures the native submit event and creates the contact. No API key lives in this repo.
- `<form name="eb-letter">` newsletter. GHL workflow "Newsletter welcome" (trigger: External tracking event, Form Submitted, External Form is `eb-letter`) tags `newsletter`, `source-website` and sends the welcome email.
- `<form name="eb-question">` ask form. GHL workflow "Website question" tags `question-website` and emails the account users.
Keep those `name` values if you edit the forms, or update the workflow triggers.

Affiliate link status: `AFFILIATE-LINKS.md`.
