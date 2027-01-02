# Platform-Inventory

Canonical, version-controlled home for the SERVIR Platform Ecosystem engineering plan — so the plan,
its decisions, and their rationale are readable by people and by other LLM sessions without depending
on a specific claude.ai conversation.

**Live site:** https://servir-ai.github.io/Platform-Inventory/

## Contents

### The plan, as a site

| Page | Section |
|---|---|
| [`index.html`](index.html) | Overview and contents |
| [`01-architecture.html`](01-architecture.html) | How to build this: the shared system and the build order |
| [`02-gateway.html`](02-gateway.html) | Gateway & integration architecture · 263-repo triage, and what runs today |
| [`03-geoai.html`](03-geoai.html) | GeoAI strategy alignment |
| [`04-global-risk.html`](04-global-risk.html) | Global Risk (RiskMap) — 23 hazards × 3 clocks |
| [`04-global-risk-methods.html`](04-global-risk-methods.html) | Global Risk methods: the front page to the full method of every hazard model |
| [`methods/`](methods/) | One full page per hazard: example map, test results, method, equations, data, regional rules, limits and papers |
| [`methods/who-and-what-is-at-risk.html`](methods/who-and-what-is-at-risk.html) | People, vulnerable groups, infrastructure and environment: what each hazard model counts. Statuses live in `data/risk-coverage.json` |
| [`04-global-risk-engineering.html`](04-global-risk-engineering.html) | Global Risk engineering detail, and notes on the use cases |
| [`05-food-security.html`](05-food-security.html) | Food Security (AgriNexus): status dashboard, 11 crops × 4 questions |
| [`05-food-security-methods.html`](05-food-security-methods.html) | Food Security methods: the front page to the full method of every part and crop |
| [`methods-food/`](methods-food/) | One full page per part or crop: example maps and charts, test results, method, equations, data, limits and papers |
| [`05-food-security-engineering.html`](05-food-security-engineering.html) | Food Security engineering detail, and notes on the use cases |
| [`06-nrm.html`](06-nrm.html) | Natural Resource Management (LCEM): status dashboard, 12 themes × 3 clocks. Statuses live in `data/nrm-status.json` |
| [`06-nrm-themes.html`](06-nrm-themes.html) | Sends people to `06-nrm.html`. Its words still live in `source/06-nrm-themes.html`, and `site-builder/nrm_themes.py` puts them inside the themes of the main page |
| [`06-nrm-engineering.html`](06-nrm-engineering.html) | Natural Resource Management engineering detail: build matrix, data layers, contracts and agents |
| [`06-nrm-methods.html`](06-nrm-methods.html) | Natural Resource Management methods: the front page to the full method of every theme |
| [`methods-nrm/`](methods-nrm/) | One full page per theme, plus the change detector and the shared tools: maps, charts, test results, equations, every method in full, data, limits and papers |
| [`platform-services.html`](platform-services.html) | The SERVIR MCP: what it holds today, what each platform will add, and all 130 platform services |
| [`07-shared-infra.html`](07-shared-infra.html) | Cross-platform shared infrastructure |
| [`roadmap.html`](roadmap.html) | Roadmap to 2030: what comes first, four phases, 23 tracked decisions (was `08-decisions.html`) |
| [`09-services.html`](09-services.html) | 123 hub services, with status and user institution |
| [`10-nasa.html`](10-nasa.html) | 34 NASA programme assets beyond SERVIR |
| [`sources.html`](sources.html) | Sources and naming: the source record, and which words to use (was `11-appendix.html`) |

The pages follow the SERVIR Design System. They are **built**, so do not edit them by hand:

| Folder | What it holds |
|---|---|
| [`source/`](source/) | The words, tables, charts and pictures of each page. Edit here |
| [`data/`](data/) | Statuses, services and the weekly sweep |
| [`site-builder/`](site-builder/) | Puts the source pages in order, in the new look, and adds the maps and infographics |
| [`assets/site/`](assets/site/) | Styles, script, fonts and globes of the built pages. `kept.css`, `modes.css`, `model-map.js` and `model-map-data.js` are made by the builder |

The site has a light and a dark mode, after the Dark mode section of the SERVIR Design System. It follows the visitor's device,
and the switch in the menu bar overrides that and is remembered. Write plain colors, such as `background:#d6e6f1`, for light mode:
the builder ([`site-builder/modes.py`](site-builder/modes.py)) gives each one a dark partner and lists both in `assets/site/modes.css`.
To set a dark color by hand, add it to `SET` in that file. The design system's own dark values are in `data/design-tokens-dark.json`.
Pictures and maps saved as image files look the same in both modes, and so do the slides and the document.

The slides and the document export come from the same builder, so they have the same look. The plan on one page
is retired: `full-plan.html` only sends visitors to the Overview, and the two old addresses above send them to the new pages. `.nojekyll` stops GitHub Pages running the files through Jekyll.

### Supporting records

- [`servir-platform-inventory-repo.md`](servir-platform-inventory-repo.md) — decision/context record:
  why this repo is the canonical source, what was and wasn't carried over, and constraints future
  sessions (Claude or otherwise) should know about before changing how this is maintained.
- [`RED_TEAM_REVIEW.md`](RED_TEAM_REVIEW.md) — adversarial review of the engineering plan: architectural
  risk, feasibility gaps, governance/equity issues, internal inconsistencies, and a prioritized list of
  the top 5 fixes needed before the plan should be treated as fundable/buildable.
- [`OPEN_DATA_SOURCES.md`](OPEN_DATA_SOURCES.md) — verified reference of open datasets and microservices
  the Gateway could integrate with: world population, building/settlement footprints, crop data, field
  boundaries, and adjacent open EO/hazard APIs — each with access method, license, and integration notes.
- [`planscape-review.md`](planscape-review.md) — 10 Sept 2026 check of Planscape, Collect Earth Online and
  Forest Data Partnership against the plan; Planscape was the gap, now §06 N7 and Decision #23.
- [`fdp-review.md`](fdp-review.md) — 10 Sept 2026 correction: FDP is a code/model ecosystem, not a map
  feed; palm oil moves from New build to Partner (`palm_model_2026a`), Whisp attribution fixed (§05 F7).
- [`brand/README.md`](brand/README.md) — SERVIR design-system rules applied to the site and where the
  logo (`assets/servir-logo.png`) came from.

### Other formats

- [`SERVIR-Engineering-Plan.pptx`](SERVIR-Engineering-Plan.pptx): the plan as a 152-slide deck to read, with every
  part of the earlier 74 slides, plus the maps, charts and MCP pages of the site. Words are in `source/slides.json`,
  pictures in `source/slides/`. It uses Plus Jakarta Sans, and another font takes its place on machines without it.
- [`SERVIR-Engineering-Plan-doc.html`](SERVIR-Engineering-Plan-doc.html): the plan as one document that Google Docs
  can import. Words are in `source/document.html`, and the diagrams of the site are added as pictures.

## Maintenance

Keeping this register current is a repo job, not a person's job. [`.github/workflows/inventory-sweep.yml`](.github/workflows/inventory-sweep.yml)
runs [`scripts/sweep.py`](scripts/sweep.py) on a schedule (Mondays 14:00 UTC) and on demand via
**Actions → Inventory sweep → Run workflow**.

The sweep refreshes the two mechanical parts of the register:

1. the SERVIR GitHub organisations' repository inventory, and
2. the SERVIR App Center service status badges.

It writes `data/servir-repos.json`, `data/appcenter.json` and `data/CHANGES.md`, and **opens a pull
request only when something actually changed** — a quiet week produces no PR. It runs on the built-in
`GITHUB_TOKEN`; no secret needs configuring.

Three deliberate safeguards, because a silent failure here is worse than no sweep at all:

- **Empty fetch.** If a fetch returns nothing for every org, the sweep **keeps the previous snapshot**
  rather than overwriting the baseline with an empty one — otherwise one blocked run would make the
  next run report every service as new.
- **Unparseable badges.** If App Center pages fetch fine but 80%+ carry no recognisable status badge,
  the sweep treats that as a markup change, keeps the previous snapshot and says so. Without this, a
  changed page template would give every service an empty status, the diff would go quiet, and the
  sweep would look healthy while reporting nothing at all.
- **Per-subsystem, not global.** A stale subsystem has its snapshot substituted back in, so its own
  diff is empty by construction. The PR gate is `changed = bool(changes)` and nothing more — an
  earlier version also gated on "did anything go stale", which meant *a blocked GitHub fetch would
  suppress a real App Center status change in the same run*. It no longer does.

Any run that fell back says so under **Attention** in `data/CHANGES.md`.

**Verified against the live site, 9 September 2026.** The crawler parses the *listing* page, not
detail pages: status is a CSS class on each card (`inactive`, or absent), which is the only status
this source publishes — a binary, not a graded badge. Detail pages carry no status at all and their
`<title>` is boilerplate identical for every app. An earlier version of this script walked 95 detail
pages looking for status words in the page text; it would have found none and reported silence
forever. The shipped pattern was checked against the live DOM: **79 of 79 cards parsed, all 5
inactive entries correct.** One request now, not 95.

Note for anyone re-testing from a Claude sandbox: `appcenter.servirglobal.net` is not in the
default egress allowlist there, so the crawl returns nothing and the first safeguard fires. That is
the sandbox, not the script. GitHub Actions runners reach it fine.

## Updating a page

1. Edit the page in `source/`, for example `source/06-nrm.html`. To change a status, edit the file in `data/`
   and run its script (below).
2. Run `python site-builder/build.py` (needs `pip install beautifulsoup4`). It writes every page again.
3. Run `python scripts/check_site.py`. It looks for broken links, missing parts and wording that the design system leaves out.
4. Commit the source and the built pages together.

The build also writes the document export from `source/document.html`.

## Changing a film

Each platform page and `01-architecture.html` have a film near the top. Everything about it is in [`data/films.json`](data/films.json).

1. Put the new film in [`films/`](films/), at most 100 MB, and its captions in `data/films/`. The captions also make the written words on the page.
2. Save a picture from the film as `assets/site/film-<key>.jpg` (1280 by 720).
3. In `data/films.json`, set the length and the second at which each chapter starts. Then build as above.

If a film is on YouTube, add `"youtube": "<video id>"` to its entry. The page then plays it from there, and `src` is not used.

## Updating the document and the slides

The document and the slides have their own words, so change a fact in `source/document.html` and `source/slides.json` too.

1. Run `python site-builder/build.py`. It writes the document export with the pages.
2. If a map or diagram changed, serve the folder that holds the repository, run
   `node site-builder/pictures.js http://localhost:8000/Platform-Inventory/` and `python site-builder/shrink.py`,
   and build again. This draws the pictures in `site-builder/pictures/`.
3. Run `python site-builder/slides.py`, then `node site-builder/slides.js`. Many slides (the MCP, maps, bars and
   decisions) are drawn from the built pages, so they follow the site.

These steps need `pip install beautifulsoup4 fonttools brotli pillow` and `npm install pptxgenjs jszip playwright`.

## Updating the Food Security status board

Change a status in `data/food-security-status.json`, then run `python scripts/build_food_status.py`.
It rewrites the picture, the four checks, the crop table, the list of pieces and the counts in `source/05-food-security.html`.
Then run `python site-builder/build.py`. The Natural Resource Management board and the service list work the same way,
with `scripts/build_nrm_status.py` and `scripts/build_platform_services.py`.
Statuses follow the status files in the private SERVIR-FSP repository, reworded for a public page.

## After changing a style or script

Run `python scripts/stamp_assets.py`. It puts a new version on the links to `assets/*.css` and `assets/*.js`,
so a returning visitor's browser fetches the new file with the new page.
