# Personal website — Benedick Andrade

A personal research site: plain HTML and CSS, built by one short Python script from text files.
No JavaScript, except KaTeX (bundled locally), which loads only on pages that contain math.

## Editing

All content is in `content/`. You should rarely need to touch `templates/` or `static/style.css`.

| What | File |
|---|---|
| Name, email, ORCID, GitHub, nav, home-page "Currently" list | `content/site.yml` |
| Home intro, Research, About, Contact | `content/pages/*.md` |
| Projects | `content/data/projects.yml` |
| Publications (Published / Preprints / In progress) | `content/data/publications.yml` |
| Reading list | `content/data/reading.yml` |
| Code index | `content/data/code.yml` |
| CV | `content/data/cv.yml` (publications and projects are pulled in automatically) |
| PDF CV | drop it at `static/files/cv.pdf`; the download link appears by itself |
| Figures | `static/img/` |

**Placeholders.** Anything written as `[[TODO: …]]` shows up on the site as a yellow
"to fill in" marker, and `python build.py` lists every one that's left. Search the repo for `[[TODO` to find them.

**Math.** `$…$` inline and `$$…$$` display, anywhere: notes, pages and YAML fields.

## Adding a note

1. Copy `content/notes/_template.md` to `content/notes/my-note.md` (the filename becomes the URL).
2. Fill in the front matter (`title`, `date`, `category`, `summary`) and write Markdown.
3. Rebuild. The note appears on the Notes index under its category, and on the home page if it's recent.

The categories are Physics, Computational Materials, Research Notes, PhD / Research and Tutorials.
A new category name in front matter is added automatically.
Files starting with `_`, or with `hidden: true`, are not published.

The four notes included are **starter drafts**. Check the physics, rewrite them in your own voice,
or delete them. The same goes for the short descriptions in the reading list.

## Building locally

```bash
pip install -r requirements.txt
python build.py --serve      # http://localhost:8000
```

## Publishing on GitHub Pages

1. Create a repository named `<your-username>.github.io` (or any name, for a `/<name>/` sub-path; links are relative so both work).
2. Push this folder to `main`.
3. In the repository: Settings → Pages → Source: **GitHub Actions**.

Each push rebuilds and redeploys the site (`.github/workflows/deploy.yml`).
