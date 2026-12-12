# research-lab

Ad-hoc quant research Pages — bank fundamentals forecasting, Y-9C panels, DFM × Sinkhorn nowcasting.

**Site:** https://jgridifier.github.io/research-lab/

> Independent research lab · Not affiliated with any employer or financial institution · Not investment advice.

---

## The front page

The home is a newspaper-style front page, driven by a single data file.

**To add a story, add one entry to [`docs/stories.json`](docs/stories.json).** Do not hand-edit story cards in `docs/index.html` — `docs/assets/home.js` renders them.

Each entry has:

| Field | What it is |
|-------|------------|
| `id` | Stable slug, unique |
| `title` | Headline |
| `dek` | One- or two-sentence deck |
| `section` | One of the `sections` ids in the same file (`banking`, `methods`, `nowcasting`, `markets`, `reviews`, `tools`, `other-research`, `other-sites`) |
| `date` | `YYYY-MM-DD` (publication or first-commit date, not a later cosmetic edit) |
| `url` | Lab-relative path (`vendors/conexus/index.html`) or an absolute URL for an external site or repo |
| `external` | `true` if the URL is outside this repository’s Pages site |
| `featured` | `"lead"` (one only), `"secondary"`, or `null` |
| `kind` | `review`, `scout`, `track`, `results`, `teaching`, `learning`, `program`, `page`, `site`, or `repo` |
| `kicker` | Optional small-caps label above the headline |

Preview with `cd docs && python -m http.server 8000` and open http://localhost:8000/ — `stories.json` is fetched over HTTP, so opening the file directly (`file://`) will not render the front page.

A longer checklist is in [`CONTRIBUTING.md`](CONTRIBUTING.md).

---

## What is here

| Track | Description |
|-------|-------------|
| [Statement Forecast](docs/tracks/statement-forecast/index.html) | Non-embedding methods for joint multi-item forecasting of bank holding company statements on the FR Y-9C panel |
| [Y-9C / Yahoo Bank Panel](docs/tracks/y9c-panel/index.html) | FR Y-9C pipeline and [next-quarter NII forecast results](docs/tracks/y9c-panel/results/index.html); historical Yahoo notes |
| [DFM × Sinkhorn](docs/tracks/dfm-sinkhorn/index.html) | Literature at the intersection of dynamic factor models and Sinkhorn / entropic OT as observation loss |
| [lblkit](https://github.com/jgridifier/lblkit) | Python package for line-by-line document comparison: mapping gap audits, meaning-aware redlines, recovery plan comparison. Moved to its own repo; install it as a package |

Each track has:
- An **overview** page (`index.html`)
- One or more **teaching pages** (method intuition, worked sketches)
- **Lit memos** (structured literature synthesis)

---

## Y-9C pipeline

From the repository root, run `make y9c` for the full pipeline, notebook and results page, or `make y9c-data` for download + panel build. Both install pinned dependencies into `.venv` when needed. Requires Python 3.13 with venv/pip and make. The data cache under `tracks/y9c-panel/data/` is gitignored.

See the [pipeline README](tracks/y9c-panel/README.md) and [results](docs/tracks/y9c-panel/results/index.html).

## Statement Forecast pipeline

Run `make statement-forecast` for the empirical-Bayes panel notebook and results page, reusing the
Y-9C data pipeline and baselines. Run `make statement-forecast-test` for synthetic tests. The fixed
[pre-registration](tracks/statement-forecast/test_design.json) covers next-quarter NII, noninterest
income and expense; see the [pipeline README](tracks/statement-forecast/README.md). Commit the
pre-registration separately before the first real-data run; the notebook verifies the file against
the pinned pre-registration digest (commit `3ea20c8`) and requires a clean working tree.

---

## Adding a new track

### 1. Create the directory

```bash
mkdir -p docs/tracks/<track-slug>
```

Use a short, kebab-case slug (e.g. `credit-spread`, `macro-nowcast`).

### 2. Copy the page template

Each track needs at minimum one `index.html`. Start from an existing track:

```bash
cp docs/tracks/dfm-sinkhorn/index.html docs/tracks/<track-slug>/index.html
```

Edit the copy:
- Update `<title>` and `<meta name="description">`.
- Update the `<header>` eyebrow, `<h1>`, and sub-text.
- Update the `active` class on the `<nav>` link (or add a new nav item — see step 4).
- Update breadcrumb `<nav>`.
- Replace track resource list and overview prose.

### 3. Add teaching and lit-memo pages (optional)

For a teaching page, copy `docs/tracks/dfm-sinkhorn/teaching.html` and edit the body content.

For a lit memo, copy `docs/tracks/dfm-sinkhorn/lit-memo.html`.

Both files reference `../../assets/site.css` — keep that relative path intact.

### 4. Wire the front page, and the track nav

**To add a story, add one entry to `docs/stories.json`.** That is what puts the track on the lab home (lead, secondary, or Index-only, depending on `featured`). See [The front page](#the-front-page) for the fields.

If the track uses the shared navy nav on its own pages, add it to the top `<nav>` in those pages:

```html
<li><a href="../../tracks/<track-slug>/index.html">Track Name</a></li>
```

### 5. Commit and push

```bash
git add docs/
git commit -m "feat: add <track-slug> track"
git push origin main
```

GitHub Actions will deploy to Pages automatically (see `.github/workflows/pages.yml`).

---

## Publishing a study killed at burn-in

A pre-registered study whose burn-in gate killed it is still published, as a negative result. Write a config
`scripts/killed_at_burnin/<slug>.json` (see `fdic-sod-ot.json`: slug, name, source_dir, the pinned files with their
sha256, which file is the design and which the teaching page, the verdict/what/rule/record text, the metric rows and
the index card text), then:

```bash
python scripts/publish_killed_at_burnin.py scripts/killed_at_burnin/<slug>.json --check   # dry run, writes nothing
python scripts/publish_killed_at_burnin.py scripts/killed_at_burnin/<slug>.json           # publish
```

It stops if any pinned hash is missing from the source directory, or if the design is not `KILLED_AT_BURNIN`
with `oos_authorized: false`. It copies the files byte-for-byte to `tracks/<slug>/prereg/` and re-checks the hashes,
renders `docs/tracks/<slug>/index.html`, publishes the teaching page verbatim as `learning.html`, and adds the
index card and learning link only if they are missing. Re-running it changes nothing (CFPB and FDIC both
regenerate with no diff). Add a `tracks/<slug>/tests/test_prereg_pin_<slug>.py` (copy the FDIC one) and list the
directory in `PIN_TESTS` in the Makefile; `make pins-test` runs them.

Lab plans and pinned pre-registrations that are not killed are rendered from Markdown by
`scripts/render_lab_plan.py`; the CP funding pages are rebuilt with `sh scripts/render_cp_pages.sh` (`--check` to verify).

---

## Local preview

No build step is required. Individual track pages can be opened as files. The front page
fetches `stories.json`, so serve the `docs/` folder over HTTP:

```bash
cd docs
python -m http.server 8000
# open http://localhost:8000
```

---

## Theme

The site uses the `docs/assets/site.css` stylesheet. Key design tokens:

| Token | Value | Role |
|-------|-------|------|
| `--nav-bg` | `#0a2540` | Top nav background |
| `--text-primary` | `#0c1a27` | Body text |
| `--surface` | `#ffffff` | Card / content background |
| `--accent` | `#0a4080` | Links, callout borders |
| `--font-sans` | Inter | UI + body |
| `--font-mono` | IBM Plex Mono | Code blocks |

**Theme constraints (locked):**
- No gold or amber accents.
- No rounded corners (use `border-radius: 0` or at most `2px` for subtle detail).
- No GS logos, wordmarks, "Goldman Sachs", firm product names, or copied GS assets/CSS.

---

## What is excluded

- `forma-release/`, `proforma-20q/`, HF checkpoints
- Raw panels / CSVs
- Secrets or credentials
- Gated licenses or paywalled assets

---

## Hosting

GitHub Pages deploys from the `docs/` folder on `main` via
`.github/workflows/pages.yml`. The workflow runs on every push to `main`
and on manual dispatch.
