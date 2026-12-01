#!/usr/bin/env python3
"""Build the website.

    pip install markdown pyyaml jinja2
    python build.py            # writes the site to _site/
    python build.py --serve    # builds, then serves on http://localhost:8000

Everything you normally edit lives in content/:
    content/site.yml          name, links, the "Currently" list
    content/pages/*.md        home, research, about, contact (free text)
    content/data/*.yml        projects, publications, reading, code, cv
    content/notes/*.md        one file per note (front matter + Markdown)

Write [[TODO: something]] anywhere to leave a visible placeholder.
The build prints every placeholder still left.
"""
import datetime as dt
import html
import re
import shutil
import sys
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"

NOTE_CATEGORIES = [
    "Physics",
    "Computational Materials",
    "Research Notes",
    "PhD / Research",
    "Tutorials",
]

TODOS: list[tuple[str, str]] = []
_current_source = ["?"]
_math_seen = [False]

# ---------------------------------------------------------------- markdown

MATH_RE = re.compile(
    r"(\$\$.+?\$\$|\\\[.+?\\\]|\\\(.+?\\\)|(?<![\\$\w])\$(?!\s)[^$\n]+?(?<!\s)\$(?![\w$]))",
    re.S,
)
TODO_RE = re.compile(r"\[\[\s*TODO:?\s*(.*?)\]\]", re.S)


def _protect_math(text):
    """Pull math out before Markdown sees it, so _ and * survive."""
    stash = []

    def keep(m):
        stash.append(m.group(0))
        return f"KXMATHZ{len(stash) - 1}ZKX"

    # leave fenced and inline code alone
    parts = re.split(r"(```.*?```|`[^`\n]+`)", text, flags=re.S)
    for i in range(0, len(parts), 2):
        parts[i] = MATH_RE.sub(keep, parts[i])
    return "".join(parts), stash


def _restore_math(html_text, stash):
    return re.sub(
        r"KXMATHZ(\d+)ZKX",
        lambda m: html.escape(stash[int(m.group(1))], quote=False),
        html_text,
    )


def _todos(html_text):
    def span(m):
        TODOS.append((_current_source[0], m.group(1).strip()))
        label = m.group(1).strip() or "…"
        return f'<span class="todo" title="Placeholder: edit the source file">{label}</span>'

    return TODO_RE.sub(span, html_text)


def render_md(text, inline=False):
    if text is None:
        return Markup("")
    text = str(text)
    body, stash = _protect_math(text)
    if stash:
        _math_seen[0] = True
    out = markdown.markdown(
        body, extensions=["fenced_code", "tables", "footnotes", "attr_list", "toc"]
    )
    out = _restore_math(out, stash)
    if inline and out.startswith("<p>") and out.endswith("</p>") and out.count("<p>") == 1:
        out = out[3:-4]
    return Markup(_todos(out))


def has_math(text):
    return bool(text) and bool(MATH_RE.search(str(text)))


# ---------------------------------------------------------------- content


def load_yaml(name):
    p = CONTENT / "data" / f"{name}.yml"
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def split_front_matter(text):
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body.strip()
    return {}, text


def load_page(name):
    p = CONTENT / "pages" / f"{name}.md"
    meta, body = split_front_matter(p.read_text(encoding="utf-8"))
    return meta, body


def load_notes():
    notes = []
    for p in sorted((CONTENT / "notes").glob("*.md")):
        if p.name.startswith("_"):
            continue  # _template.md and other drafts you want hidden
        meta, body = split_front_matter(p.read_text(encoding="utf-8"))
        if meta.get("hidden"):
            continue
        meta.setdefault("title", p.stem.replace("-", " ").capitalize())
        meta.setdefault("category", "Research Notes")
        if meta["category"] not in NOTE_CATEGORIES:
            NOTE_CATEGORIES.append(meta["category"])
        d = meta.get("date")
        meta["date"] = d if isinstance(d, dt.date) else (dt.date.fromisoformat(str(d)) if d else None)
        meta["updated"] = meta.get("updated")
        meta["slug"] = p.stem
        meta["body"] = body
        meta["math"] = has_math(body)
        notes.append(meta)
    notes.sort(key=lambda n: n["date"] or dt.date.min, reverse=True)
    return notes


# ---------------------------------------------------------------- build


def build():
    TODOS.clear()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)

    site = yaml.safe_load((CONTENT / "site.yml").read_text(encoding="utf-8"))
    site["built"] = dt.date.today()
    site["cv_pdf_exists"] = (ROOT / "static" / "files" / "cv.pdf").exists()

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["md"] = lambda t: render_md(t, inline=True)
    env.filters["mdblock"] = lambda t: render_md(t)
    env.filters["date"] = lambda d, f="%-d %b %Y": d.strftime(f.replace("%-d", str(d.day))) if d else ""

    notes = load_notes()
    projects = load_yaml("projects")
    pubs = load_yaml("publications")
    reading = load_yaml("reading")
    code = load_yaml("code")
    cv = load_yaml("cv")
    notes_by_slug = {n["slug"]: n for n in notes}

    common = dict(site=site, notes=notes, notes_by_slug=notes_by_slug,
                  projects=projects, pubs=pubs, reading=reading, code=code, cv=cv,
                  categories=NOTE_CATEGORIES)

    def write(path, template, source, **ctx):
        _current_source[0] = source
        depth = path.count("/")
        ctx["math"] = False
        _math_seen[0] = False
        tpl = env.get_template(template)
        out = tpl.render(root="../" * depth, path=path, **common, **ctx)
        if _math_seen[0]:  # load KaTeX only on pages that contain math
            ctx["math"] = True
            out = tpl.render(root="../" * depth, path=path, **common, **ctx)
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        (OUT / path).write_text(out, encoding="utf-8")

    # free-text pages
    for name, out_path, nav in [("home", "index.html", "home"),
                                ("research", "research.html", "research"),
                                ("about", "about.html", "about"),
                                ("contact", "contact.html", "contact")]:
        meta, body = load_page(name)
        write(out_path, f"{name}.html" if (ROOT / "templates" / f"{name}.html").exists() else "page.html",
              f"content/pages/{name}.md", page=meta, body=body, nav=nav, math=has_math(body))

    write("projects.html", "projects.html", "content/data/projects.yml", nav="projects",
          math=has_math(yaml.safe_dump(projects)))
    write("publications.html", "publications.html", "content/data/publications.yml", nav="publications")
    write("reading.html", "reading.html", "content/data/reading.yml", nav="reading")
    write("code.html", "code.html", "content/data/code.yml", nav="code")
    write("cv.html", "cv.html", "content/data/cv.yml", nav="cv")
    write("notes.html", "notes_index.html", "content/notes/", nav="notes")
    for n in notes:
        write(f"notes/{n['slug']}.html", "note.html", f"content/notes/{n['slug']}.md",
              note=n, nav="notes", math=n["math"])

    print(f"Built {OUT}/  ({len(notes)} notes)")
    todos = list(dict.fromkeys(TODOS))
    if todos:
        print(f"\n{len(todos)} placeholders still to fill in:")
        for src, t in todos:
            print(f"  {src}: {t}")


def serve():
    import functools
    import http.server

    handler = functools.partial(http.server.SimpleHTTPRequestHandler, directory=str(OUT))
    print("Serving on http://localhost:8000  (Ctrl-C to stop)")
    http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
