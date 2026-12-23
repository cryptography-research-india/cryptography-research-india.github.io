<div align="center">

<a href="https://cryptography-research-india.github.io">
  <picture>
    <source media="(prefers-color-scheme: dark)" srcset="assets/images/brand/criypt-seal-dark.svg">
    <img src="assets/images/brand/criypt-seal-light.svg" alt="CRIYPT — Cryptography Researchers of India. Connect. Collaborate. Innovate." width="220" height="220">
  </picture>
</a>

# Cryptography Researchers of India

**A community directory for India's cryptographers, in academia and industry, at home and abroad.**

[![Website](https://img.shields.io/badge/website-cryptography--research--india.github.io-0b7a43?style=flat-square&logo=githubpages&logoColor=white)](https://cryptography-research-india.github.io)
[![Deploy](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/deploy.yml/badge.svg)](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/deploy.yml)
[![Validate submissions](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/validate-submissions.yml/badge.svg)](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/validate-submissions.yml)
[![Papers sync](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/fetch-recent-papers.yml/badge.svg)](https://github.com/cryptography-research-india/cryptography-research-india.github.io/actions/workflows/fetch-recent-papers.yml)
<br>
[![Built with Jekyll](https://img.shields.io/badge/built%20with-Jekyll%204-cc0000?style=flat-square&logo=jekyll&logoColor=white)](https://jekyllrb.com)
[![Last commit](https://img.shields.io/github/last-commit/cryptography-research-india/cryptography-research-india.github.io?style=flat-square)](https://github.com/cryptography-research-india/cryptography-research-india.github.io/commits)
[![Contributors](https://img.shields.io/github/contributors/cryptography-research-india/cryptography-research-india.github.io?style=flat-square)](https://github.com/cryptography-research-india/cryptography-research-india.github.io/graphs/contributors)
[![LinkedIn group](https://img.shields.io/badge/LinkedIn-group-0a66c2?style=flat-square&logo=linkedin&logoColor=white)](https://www.linkedin.com/groups/12716619/)
[![Code license: MIT](https://img.shields.io/badge/code-MIT-blue?style=flat-square)](LICENSE)
[![Content license: CC BY 4.0](https://img.shields.io/badge/content-CC%20BY%204.0-lightgrey?style=flat-square&logo=creativecommons&logoColor=white)](LICENSE-CONTENT)

[**Visit the site**](https://cryptography-research-india.github.io) ·
[**Add yourself**](https://cryptography-research-india.github.io/contribute/) ·
[Papers](https://cryptography-research-india.github.io/papers/) ·
[Positions](https://cryptography-research-india.github.io/positions/) ·
[Collaborations](https://cryptography-research-india.github.io/collaborations/)

`0x435249595054 · Encrypt. Prove. Secure.`

</div>

---

## Contents

- [What's on the site](#whats-on-the-site)
- [Contributing](#contributing)
  - [Which list am I on?](#which-list-am-i-on)
  - [Submission forms](#submission-forms)
  - [Positions and collaboration requests close on their own](#positions-and-collaboration-requests-close-on-their-own)
  - [Contributing code](#contributing-code)
- [How the site works](#how-the-site-works)
- [Repository structure](#repository-structure)
- [Brand assets](#brand-assets)
- [Contact](#contact)
- [License](#license)

## What's on the site

| | |
|---|---|
| **[People](https://cryptography-research-india.github.io/people/)** | Searchable directory of faculty, permanent and industry researchers. Filter by sector, location and topic, and open each researcher's profile page. |
| **[Emerging Researchers](https://cryptography-research-india.github.io/emerging-researchers/)** | PhD students, pre-docs and postdocs, in a separate compact list. |
| **[Labs](https://cryptography-research-india.github.io/labs/)** | Research groups, built automatically from the Lab field on People profiles. |
| **[Papers](https://cryptography-research-india.github.io/papers/)** | Every ePrint paper by a listed researcher, with abstract, BibTeX and an in-site PDF viewer. |
| **[Positions](https://cryptography-research-india.github.io/positions/)** | Open PhD, postdoc, faculty and industry roles. |
| **[Collaborations](https://cryptography-research-india.github.io/collaborations/)** | Requests for co-authors, implementation partners and students. |
| **[Posts](https://cryptography-research-india.github.io/posts/)** and **[Resources](https://cryptography-research-india.github.io/resources/)** | Community blog and curated learning material. |
| **[Search](https://cryptography-research-india.github.io/search/)** | One search across all of the above (press <kbd>/</kbd> anywhere on the site). |

## Contributing

Everything on the site comes from the community. **You don't need to write code:** the [contribution guide](https://cryptography-research-india.github.io/contribute/) asks one question, your current role or what you want to do, and opens the right GitHub form. Each submission becomes a pull request that a maintainer reviews. No GitHub account? Email [cryptography.research.india@gmail.com](mailto:cryptography.research.india@gmail.com).

### Which list am I on?

| You are… | You belong on |
|---|---|
| Faculty, a permanent researcher, or an industry researcher | **People** |
| A PhD student, pre-doc or postdoc | **Emerging Researchers** |
| Listed on Emerging Researchers and now in a faculty, permanent or industry role | **People.** Use “I've moved on” in the guide and tick *Remove my Emerging Researchers entry*. The same pull request moves you across. |

Each person appears on **exactly one** list. CI (`validate_submissions.rb`) fails if the same name appears on both. The check ignores case, accents and a leading “Dr.”/“Prof.”.

### Submission forms

Blank issues are disabled; every issue starts from one of these forms (or from the [guide](https://cryptography-research-india.github.io/contribute/)).

| Form | Use it to |
|---|---|
| **Add to People** | Add a faculty, permanent or industry researcher. Has a required *Current position* dropdown. |
| **Add to Emerging Researchers** | Add a PhD student, pre-doc or postdoc |
| **Edit My Profile** | Update a People listing: links, photo, topics, lab |
| **Edit My Emerging Researchers Entry** | Update an Emerging Researchers listing: institution, position, advisor, research area, link |
| **Post a Position** · **Close a Position** | Advertise a role, or close it early (filled / no longer hiring) |
| **Post a Collaboration Request** · **Close My Collaboration Request** | Invite collaborators, or close your request early |
| **Submit Blog Post** | Write for the community blog |
| **Add Resource** | Suggest a course, book, tool or newsletter |
| **Report an Error** | Wrong data, someone on the wrong list, broken links, site bugs |

### Positions and collaboration requests close on their own

- **Positions** close after their `deadline`. Positions without a deadline stay open (rolling).
- **Collaboration requests** close after their `expires` date. The form asks how long to keep the request open: 1, 3, 6 or 12 months. Requests without a date close 183 days after posting (`collaborations_default_open_days` in `_config.yml`).
- **Either can be closed early** with the *Close…* forms, which are also linked from each open listing's page. The `close-listing` job adds `status: closed`, `closed_on` and `closed_reason` in a pull request. It also says whether the email given matches the listing, so a maintainer can confirm before merging.
- **Closed listings** move to a collapsed *Past*/*closed* section and lose their Apply / Get in touch buttons. The site rebuilds daily, so nothing has to be pushed for listings to close.

### Contributing code

Fork the repo, make your change and open a pull request against `master`. Every PR gets a live preview at `https://cryptography-research-india.github.io/preview/pr-<number>/`. The preview link is posted as a comment on the PR, and the preview is removed when the PR closes. PRs opened from forks don't get previews.

**Run it locally** with Docker, so you don't need a local Ruby install:

```bash
docker run --rm -it -v "$PWD":/srv -w /srv -p 4000:4000 ruby:3.2 \
  sh -c "bundle install && bundle exec jekyll serve --host 0.0.0.0"
```

Then open <http://localhost:4000>. Before pushing data changes, run the same checks as CI:

```bash
ruby .github/scripts/validate_submissions.rb
```

## How the site works

- **Static site:** Jekyll 4 with a few small custom plugins, built and deployed by GitHub Actions to the `gh-pages` branch. Custom plugins work because the site is built in Actions, not by the GitHub Pages builder.
- **Data-driven pages:** People, Emerging Researchers, Labs and Papers all render from `_data/*.yml`. Profile pages (`/people/<slug>/`) and paper pages (`/papers/<id>/`) are generated, so nobody writes them by hand.
- **Papers:** a weekly workflow reads the [IACR ePrint](https://eprint.iacr.org/) feed and matches authors against People and Emerging Researchers. It adds new papers to `_data/papers.yml`, which only ever grows. Abstracts, licences, BibTeX and PDF links come from [Open Cryptology](https://opencryptology.org), an unofficial ePrint mirror; ePrint stays the canonical link.
- **Accessibility:**
  - every text colour pair meets WCAG 2.1 AA in dark and light themes;
  - it is fully keyboard operable;
  - all motion is disabled under `prefers-reduced-motion`;
  - every page works without JavaScript.

| Workflow | What it does |
|---|---|
| `deploy.yml` | Builds and deploys the site on every push to `master`, and once a day so listings close on time |
| `preview.yml` | Per-PR previews via [rossjrw/pr-preview-action](https://github.com/rossjrw/pr-preview-action) |
| `process-submissions.yml` | Turns issue-form submissions into pull requests, including moving people to People and closing listings |
| `validate-submissions.yml` | Validates data on PRs: schema, URLs, duplicates, cross-list duplicates, listing dates |
| `fetch-recent-papers.yml` | Weekly ePrint sync into `recent_papers.yml` and the `papers.yml` archive |
| `fetch-researcher-photos.yml` | Downloads and resizes submitted researcher photos |

## Repository structure

```text
_data/                   names-people.yml (People), grad-postdocs.yml (Emerging),
                         papers.yml (archive), topics.yml, navigation.yml, contribute.yml
_pages/  _layouts/  _includes/   pages and templates
_collaborations/  _positions/  _posts/  _resources/   collections (one file per entry)
_plugins/                directory_pages.rb (profile + paper pages), listing_status.rb
                         (open/closed), person_filters.rb, tex_plain.rb
assets/css/main.scss     design system: tokens for dark/light/auto, all styling
assets/js/               main.js (theme, nav, filters, copy, motion); contribute.js,
                         search.js, paper-viewer.js load only on their pages
assets/images/brand/     logo files (see below)
.github/ISSUE_TEMPLATE/  submission forms;  .github/workflows/  automation
.github/scripts/         validate_submissions.rb, fetch_recent_papers.py, backfill_papers.py, photo tools
```

## Brand assets

All logos are vector files in [`assets/images/brand/`](assets/images/brand/). Their text is converted to outlines, so they render the same everywhere.

| | File | Use |
|---|---|---|
| <img src="assets/images/brand/criypt-seal-light.svg" width="56" height="56" alt=""> | `criypt-seal-light.svg` · `criypt-seal-dark.svg` | Main logo: the seal with “Connect. Collaborate. Innovate.” |
| <img src="assets/images/brand/criypt-seal-black.svg" width="56" height="56" alt=""> | `criypt-seal-black.svg` · `criypt-seal-white.svg` | One-colour versions for print and slides |
| <img src="assets/images/brand/criypt-mark-light.svg" width="56" height="56" alt=""> | `criypt-mark-light.svg` · `criypt-mark-dark.svg` | Compact mark for small sizes (site header) |
| <img src="assets/images/brand/criypt-lockup-light.svg" width="140" alt=""> | `criypt-lockup-light.svg` · `criypt-lockup-dark.svg` | Horizontal logo for banners and slides |
| | `favicon.svg` · `favicon-32.png` · `apple-touch-icon.png` · `og-image.png` | Browser tab, home screen and link previews |

## Contact

- **Email:** [cryptography.research.india@gmail.com](mailto:cryptography.research.india@gmail.com)
- **LinkedIn:** [CRIYPT group](https://www.linkedin.com/groups/12716619/)
- **Issues and ideas:** [open an issue](https://github.com/cryptography-research-india/cryptography-research-india.github.io/issues/new/choose)

## License

- **Code** (layouts, includes, plugins, styles, scripts, workflows) is under the [MIT License](LICENSE).
- **Content** (directory data, posts, pages, listings, resources and the CRIYPT logos) is under [CC BY 4.0](LICENSE-CONTENT). You can reuse and adapt it, including commercially, if you credit *Cryptography Researchers of India (CRIYPT)* and link to the site.
- **Not covered:** researcher photos belong to the people pictured. Paper abstracts and PDFs stay under each paper's own license, shown on its page. Using the CRIYPT name or logo must not suggest CRIYPT endorses you. See [`LICENSE-CONTENT`](LICENSE-CONTENT) for details.

<div align="center">
<sub>Built by the community, for the community · <a href="https://cryptography-research-india.github.io">cryptography-research-india.github.io</a></sub>
</div>
