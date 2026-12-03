# Cryptography Researchers of India (CRIYPT)

[cryptography-research-india.github.io](https://cryptography-research-india.github.io) — a community-driven platform connecting cryptography researchers across India and the Indian diaspora.

The site includes:

- **[People](https://cryptography-research-india.github.io/people/)** — a searchable, filterable directory of faculty, permanent and industry researchers, each with a profile page (`/people/<slug>/`)
- **[Emerging Researchers](https://cryptography-research-india.github.io/emerging-researchers/)** — PhD students, pre-docs and postdocs (a separate, compact list)
- **[Papers](https://cryptography-research-india.github.io/papers/)** — an append-only archive of ePrint papers by listed researchers, each with its own page, abstract, BibTeX and an in-site PDF viewer
- **[Labs](https://cryptography-research-india.github.io/labs/)** — researchers grouped by lab/group, derived automatically from the People data (no separate content to maintain)
- **[Positions](https://cryptography-research-india.github.io/positions/)** — open PhD, postdoc, and industry openings
- **[Collaborations](https://cryptography-research-india.github.io/collaborations/)** — community requests for co-authors, implementation partners, students
- **[Posts](https://cryptography-research-india.github.io/posts/)** — community blog
- **[Resources](https://cryptography-research-india.github.io/resources/)** — curated learning material

Papers are pulled weekly from the [IACR ePrint Archive](https://eprint.iacr.org/) feed for anyone listed on People or Emerging Researchers, then enriched (abstract, licence, BibTeX, PDF) from [Open Cryptology](https://opencryptology.org), an unofficial ePrint mirror. ePrint stays the canonical link. Site-wide search lives at [/search/](https://cryptography-research-india.github.io/search/).

For the project's mission and background, see the [About](https://cryptography-research-india.github.io/about/) page.

---

## Contributing

### Adding or editing content

Most content on this site is submitted through GitHub Issue Forms, which trigger an automated workflow that opens a PR for a maintainer to review — no local setup needed. The easiest starting point is the **[contribution guide](https://cryptography-research-india.github.io/contribute/)**: it asks for your current role and opens the right form (blank issues are disabled). The templates:

| Template | Use it to |
|---|---|
| **Add to People** | Faculty, permanent and industry researchers. Has a required "Current position" dropdown and a "Remove my Emerging Researchers entry" box for people moving over |
| **Add to Emerging Researchers** | PhD students, pre-docs and postdocs |
| **Edit My Profile** | Update or add optional links (ORCID, Scholar, photo, lab, etc.) on an existing People listing |
| **Post a Position** | Advertise an open research position |
| **Post a Collaboration Request** | Invite the community to collaborate on something you're working on |
| **Add Resource** | Suggest a resource for the Resources page |
| **Submit Blog Post** | Write a post for the community blog |
| **Close My Collaboration Request** | Close your own collaboration request early (found a collaborator / no longer looking) |
| **Close a Position** | Close a position before its deadline (filled / no longer hiring) |
| **Report an Error** | Wrong data, someone on the wrong list, broken links, site bugs |

#### Collaboration requests expire

Each `_collaborations/*.md` file can set `expires: YYYY-MM-DD` (the last day it's shown as open; the form asks "How long should this stay open?" and writes this) and `status: closed` to close it early. Posters do this with the **Close My Collaboration Request** form (also linked from each open request's page); positions work the same way with **Close a Position** (positions close after their `deadline`, or stay open if they have none). The `close-listing` job adds `status: closed`, `closed_on` and `closed_reason` in a PR and says whether the given email matches the request's contact, so a maintainer can confirm before merging. Files without `expires` close 183 days after `date` (`collaborations_default_open_days` in `_config.yml`). Closed requests move to a collapsed "Past collaboration requests" section and their pages show a closed notice. `deploy.yml` rebuilds the site daily so this (and position deadlines) takes effect without a push.

#### People vs Emerging Researchers

Each person appears on **exactly one** list. `validate_submissions.rb` fails CI if the same name (case- and accent-insensitive, ignoring a leading "Dr."/"Prof.") is in both `_data/names-people.yml` and `_data/grad-postdocs.yml`.

**Moving on (graduation):** when a student or postdoc takes a faculty, permanent or industry role, they submit **Add to People** with "Remove my Emerging Researchers entry" ticked. The `add-researcher` job in `process-submissions.yml` then removes their `grad-postdocs.yml` entry in the same PR. For manual PRs, make both edits in one PR.

Submissions are validated automatically (`.github/scripts/validate_submissions.rb`) before a maintainer merges them.

### Contributing code

For layout, styling, or automation changes, fork the repo, make your changes, and open a pull request against `master`.

**Local development** (via Docker — no local Ruby/Jekyll install needed):

```bash
docker run --rm -it -v "$PWD":/srv -w /srv -p 4000:4000 ruby:3.2 \
  sh -c "bundle install && bundle exec jekyll serve --host 0.0.0.0"
```

Then open `http://localhost:4000`.

### Repo structure

- `_pages/`, `_layouts/`, `_includes/` — site pages and templates (People, Labs, Positions, Collaborations, Posts, Resources, etc.)
- `_data/*.yml` — structured data backing People (`names-people.yml`), Emerging Researchers (`grad-postdocs.yml`) and Labs, the controlled vocabulary (`topics.yml`), the header nav (`navigation.yml`), the contribution-guide routes (`contribute.yml`), and the bot-written `recent_papers.yml` / append-only `papers.yml`
- `_plugins/person_filters.rb` — custom Liquid filters (email obfuscation, initials)
- `_plugins/directory_pages.rb` — generates `/people/<slug>/` and `/papers/<id>/` pages from `_data` (custom plugins are fine: the site is built by Actions, not the GitHub Pages builder)
- `_positions/`, `_collaborations/`, `_resources/` — Jekyll collections; each entry gets its own page (e.g. `/positions/<slug>/`, `/collaborations/<slug>/`) in addition to appearing on its listing page
- `assets/css/main.scss` — the design system (colour tokens for dark/light/auto, all WCAG AA-checked) and all styling
- `assets/js/main.js` — theme, nav, filters (URL-synced), deep-link highlighting, copy buttons, motion (fully disabled under `prefers-reduced-motion`); `contribute.js`, `search.js` and `paper-viewer.js` (lazy-loads PDF.js) load only on their pages
- `.github/ISSUE_TEMPLATE/` — the submission forms described above
- `.github/workflows/process-submissions.yml` — turns issue submissions into PRs
- `.github/workflows/fetch-recent-papers.yml` — weekly job that opens a PR with new papers (`recent_papers.yml` + the `papers.yml` archive); `.github/scripts/backfill_papers.py` rebuilds the archive from git history
- `.github/workflows/fetch-researcher-photos.yml`, `.github/scripts/fetch_photos.py`, `.github/scripts/resize_photo.py` — download and resize researcher photos submitted via issue forms
- `.github/scripts/validate_submissions.rb` — CI validation run on submission PRs
- `.github/workflows/preview.yml` — builds every PR and publishes it at `/preview/pr-<number>/` using [rossjrw/pr-preview-action](https://github.com/rossjrw/pr-preview-action), which posts a sticky comment with the link and removes the preview when the PR closes (not available for PRs from forks)

## Troubleshooting

Questions about Jekyll itself (not specific to this site) are best asked on the [Jekyll Forum](https://talk.jekyllrb.com/) or [Stack Overflow](https://stackoverflow.com/questions/tagged/jekyll). For anything else, [open an issue](https://github.com/cryptography-research-india/cryptography-research-india.github.io/issues) or email cryptography.research.india@gmail.com.
