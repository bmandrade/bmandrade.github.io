# Personal website — Benedick Andrade

A personal research site: plain HTML and CSS, built by one Python script (`build.py`) from
Markdown and YAML. There's no JavaScript, except bundled KaTeX on pages with maths and a few
lines on the search page. Deployed to GitHub Pages by GitHub Actions.

```
content/      everything you write         (Markdown + YAML)
templates/    page layouts                 (Jinja2 HTML; rarely touched)
static/       CSS, fonts, KaTeX, images    (copied as-is)
build.py      content + templates -> _site/
```

## Where things live

| What | File |
|---|---|
| Name, links, navigation, home-page **Currently**, **Currently learning**, note categories | `content/site.yml` |
| Home intro, About, Contact | `content/pages/*.md` |
| Research themes | `content/data/research.yml` |
| Projects | `content/data/projects.yml` |
| Papers (Published / Preprints / In progress) | `content/data/publications.yml` |
| Resources | `content/data/resources.yml` |
| Code index | `content/data/code.yml` |
| CV | `content/data/cv.yml` (papers and projects are pulled in automatically) |
| PDF CV | `static/files/cv.pdf`; the download link appears by itself |
| Notes | `content/notes/*.md`, one file per note |
| Images | `static/img/` |

**Placeholders.** Write `[[TODO: …]]` anywhere. It shows as a yellow "to fill in" marker, and
`python build.py` lists every one that's left.

**Maths.** `$…$` inline and `$$…$$` display, anywhere: notes, pages and YAML fields.

**Tags.** Notes (`tags:` in front matter), resources and projects (`tags:` lists) share one tag
space. `tags.html` gathers everything per topic, and related notes are picked by shared tags.

## Common tasks

**Add a note.** Copy `content/notes/_template.md` to `content/notes/my-topic.md` (the filename
becomes the URL). Set `title`, `date`, `category`, `summary` and `tags`, write Markdown, and
rebuild. It appears under its category, on the home page, in tags, search and the RSS feed.
Remove `status: draft` when you're happy with it. Files starting with `_`, or with
`hidden: true`, are not published.

**Add a paper.** Add an entry under the right section in `content/data/publications.yml`:
title, authors (your name in `**bold**`), venue, year, a one-line description, and only the links
that exist. When a preprint is published, move it from *Preprints* to *Published* and add the DOI.

**Add a project.** Add an entry at the top of `content/data/projects.yml`. Copy an existing one;
the fields are explained at the top of the file. Set `featured: true` to show it on the home page.

**Add a resource.** Add an item to a category in `content/data/resources.yml`. The `note` should
answer: why would I send someone here?

**Update the CV.** Edit `content/data/cv.yml`, and replace `static/files/cv.pdf`.

**Change what's current.** `currently:` and `learning:` in `content/site.yml`.

## Build and preview

```bash
pip install -r requirements.txt
python build.py --serve      # http://localhost:8000, Ctrl-C to stop
```

## Deploy

Push to `main`. GitHub Actions runs `build.py` and publishes `_site/`
(`.github/workflows/deploy.yml`). One-time setup: repository **Settings → Pages → Source:
GitHub Actions**.

The build also writes `feed.xml` (RSS for notes), `sitemap.xml`, `robots.txt` and
`search-index.json`, plus canonical links, OpenGraph and Twitter tags, and schema.org metadata.
Old addresses (`publications.html`, `reading.html`) forward to the new pages.

Fonts: Source Serif 4, Source Sans 3 and Source Code Pro, self-hosted under the SIL Open Font
License. KaTeX is MIT-licensed.
