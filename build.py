#!/usr/bin/env python3
"""Build the website.

    pip install -r requirements.txt
    python build.py            # writes the site to _site/
    python build.py --serve    # builds, then serves on http://localhost:8000

Everything you normally edit lives in content/:
    content/site.yml             name, links, home "Currently", "Learning", note categories
    content/pages/*.md           home intro, about, contact (free text)
    content/data/research.yml    research themes
    content/data/projects.yml    projects
    content/data/publications.yml  papers
    content/data/resources.yml   curated resources
    content/data/code.yml        code index
    content/data/cv.yml          CV
    content/notes/*.md           one file per note (front matter + Markdown)

Write [[TODO: something]] anywhere to leave a visible placeholder.
The build prints every placeholder still left.
"""
import datetime as dt
import html
import json
import re
import shutil
import sys
from email.utils import format_datetime
from pathlib import Path

import markdown
import yaml
from jinja2 import Environment, FileSystemLoader
from markupsafe import Markup

ROOT = Path(__file__).parent
CONTENT = ROOT / "content"
OUT = ROOT / "_site"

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


def _wrap_tables(html_text):
    # wide tables scroll sideways on phones instead of breaking the layout
    return re.sub(r"(<table>.*?</table>)", r'<div class="table-wrap">\1</div>', html_text, flags=re.S)


def render_md(text, inline=False, toc=False):
    if text is None:
        return Markup("")
    text = str(text)
    body, stash = _protect_math(text)
    if stash:
        _math_seen[0] = True
    md = markdown.Markdown(
        extensions=["fenced_code", "tables", "footnotes", "attr_list", "toc"],
        extension_configs={"toc": {"toc_depth": "2-3"}},
    )
    out = md.convert(body)
    out = _wrap_tables(_restore_math(out, stash))
    if inline and out.startswith("<p>") and out.endswith("</p>") and out.count("<p>") == 1:
        out = out[3:-4]
    out = Markup(_todos(out))
    if toc:
        return out, [(t["id"], _restore_math(t["name"], stash)) for t in md.toc_tokens]
    return out


def has_math(text):
    return bool(text) and bool(MATH_RE.search(str(text)))


def plain_text(text):
    """Markdown -> rough plain text, for search, descriptions and reading time."""
    text = TODO_RE.sub("", str(text or ""))
    text = re.sub(r"```.*?```", " ", text, flags=re.S)
    text = re.sub(r"\$\$.+?\$\$", " ", text, flags=re.S)
    text = re.sub(r"!\[[^\]]*\]\([^)]*\)", " ", text)
    text = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", text)
    text = re.sub(r"[`*_#>|$\\]", "", text)
    return re.sub(r"\s+", " ", text).strip()


def slugify(s):
    s = re.sub(r"[^\w\s-]", "", str(s).lower()).strip()
    return re.sub(r"[\s_]+", "-", s)


# ---------------------------------------------------------------- content


def load_yaml(name):
    p = CONTENT / "data" / f"{name}.yml"
    if not p.exists():
        return {}
    return yaml.safe_load(p.read_text(encoding="utf-8")) or {}


def split_front_matter(text):
    if text.startswith("---"):
        _, fm, body = text.split("---", 2)
        return yaml.safe_load(fm) or {}, body.strip()
    return {}, text


def load_page(name):
    p = CONTENT / "pages" / f"{name}.md"
    return split_front_matter(p.read_text(encoding="utf-8"))


def as_date(d):
    if d is None or isinstance(d, dt.date):
        return d
    return dt.date.fromisoformat(str(d))


def load_notes(categories):
    notes = []
    for p in sorted((CONTENT / "notes").glob("*.md")):
        if p.name.startswith("_"):
            continue  # _template.md and other files you want hidden
        meta, body = split_front_matter(p.read_text(encoding="utf-8"))
        if meta.get("hidden"):
            continue
        meta.setdefault("title", p.stem.replace("-", " ").capitalize())
        meta.setdefault("category", "Research Notes")
        if meta["category"] not in [c["name"] for c in categories]:
            categories.append({"name": meta["category"], "blurb": ""})
        meta["date"] = as_date(meta.get("date"))
        meta["updated"] = as_date(meta.get("updated"))
        meta["tags"] = meta.get("tags") or []
        meta["slug"] = p.stem
        meta["url"] = f"notes/{p.stem}.html"
        meta["body"] = body
        words = len(plain_text(body).split())
        meta["minutes"] = max(1, round(words / 220))
        notes.append(meta)
    notes.sort(key=lambda n: n["date"] or dt.date.min, reverse=True)
    return notes


def related_notes(note, notes, k=4):
    """Rank other notes by shared tags (strong), same category (weak), explicit links."""
    mine = {t.lower() for t in note["tags"]}
    explicit = set(note.get("related") or [])
    scored = []
    for other in notes:
        if other is note:
            continue
        score = 2 * len(mine & {t.lower() for t in other["tags"]})
        score += 1 if other["category"] == note["category"] else 0
        score += 10 if other["slug"] in explicit else 0
        if score:
            scored.append((score, other["date"] or dt.date.min, other))
    scored.sort(key=lambda x: (x[0], x[1]), reverse=True)
    return [o for _, _, o in scored[:k]]


def build_tag_index(notes, resources, projects):
    tags = {}

    def add(tag, kind, item):
        key = slugify(tag)
        entry = tags.setdefault(key, {"name": tag, "slug": key, "notes": [], "resources": [], "projects": []})
        entry[kind].append(item)

    for n in notes:
        for t in n["tags"]:
            add(t, "notes", n)
    for cat in resources.get("categories", []):
        for r in cat.get("items", []):
            for t in r.get("tags") or []:
                add(t, "resources", r)
    for p in projects.get("projects", []):
        for t in p.get("tags") or []:
            add(t, "projects", p)
    return sorted(tags.values(), key=lambda e: e["name"].lower())


# ---------------------------------------------------------------- build


def build():
    TODOS.clear()
    if OUT.exists():
        shutil.rmtree(OUT)
    shutil.copytree(ROOT / "static", OUT)

    site = yaml.safe_load((CONTENT / "site.yml").read_text(encoding="utf-8"))
    site["built"] = dt.date.today()
    site["base_url"] = (site.get("base_url") or "").rstrip("/")
    site["cv_pdf_exists"] = (ROOT / "static" / "files" / "cv.pdf").exists()
    categories = [dict(c) for c in site.get("note_categories", [])]

    env = Environment(loader=FileSystemLoader(ROOT / "templates"), autoescape=True,
                      trim_blocks=True, lstrip_blocks=True)
    env.filters["md"] = lambda t: render_md(t, inline=True)
    env.filters["mdblock"] = lambda t: render_md(t)
    env.filters["plain"] = plain_text
    env.filters["slug"] = slugify
    # %-d is not portable (fails on Windows), so the day is substituted by hand
    env.filters["date"] = lambda d, f="%-d %b %Y": d.strftime(f.replace("%-d", str(d.day))) if d else ""

    notes = load_notes(categories)
    research = load_yaml("research")
    projects = load_yaml("projects")
    pubs = load_yaml("publications")
    resources = load_yaml("resources")
    code = load_yaml("code")
    cv = load_yaml("cv")
    notes_by_slug = {n["slug"]: n for n in notes}
    tags = build_tag_index(notes, resources, projects)
    tag_counts = {t["slug"]: len(t["notes"]) + len(t["resources"]) + len(t["projects"]) for t in tags}

    # which projects mention each note
    for n in notes:
        n["projects"] = [p for p in projects.get("projects", []) if n["slug"] in (p.get("notes") or [])]

    common = dict(site=site, notes=notes, notes_by_slug=notes_by_slug, research=research,
                  projects=projects, pubs=pubs, resources=resources, code=code, cv=cv,
                  categories=categories, tags=tags, tag_counts=tag_counts)
    pages = []  # (path, lastmod) for the sitemap

    def write(path, template, source, title=None, description=None, og_type="website", **ctx):
        _current_source[0] = source
        depth = path.count("/")
        canonical = site["base_url"] + "/" + ("" if path == "index.html" else path)
        meta = dict(title=title, description=description or site["description"],
                    canonical=canonical, og_type=og_type)
        tpl = env.get_template(template)
        args = dict(root="../" * depth, path=path, meta=meta, **common, **ctx)
        _math_seen[0] = False
        out = tpl.render(math=False, **args)
        if _math_seen[0] or ctx.get("force_math"):  # load KaTeX only on pages with math
            out = tpl.render(math=True, **args)
        (OUT / path).parent.mkdir(parents=True, exist_ok=True)
        (OUT / path).write_text(out, encoding="utf-8")
        pages.append((canonical, ctx.get("lastmod")))

    # --- pages
    meta, body = load_page("home")
    write("index.html", "home.html", "content/pages/home.md + content/site.yml",
          body=body, nav="home")
    for name in ("about", "contact"):
        meta, body = load_page(name)
        write(f"{name}.html", "page.html", f"content/pages/{name}.md", title=meta.get("title"),
              description=meta.get("description"), page=meta, body=body, nav=name)

    write("research.html", "research.html", "content/data/research.yml", title="Research",
          description=research.get("description"), nav="research")
    write("projects.html", "projects.html", "content/data/projects.yml", title="Projects",
          description="Research projects: the question, the approach, the methods, and where each stands.",
          nav="projects")
    write("papers.html", "papers.html", "content/data/publications.yml", title="Papers",
          description="Papers and preprints, grouped by status.", nav="papers")
    write("resources.html", "resources.html", "content/data/resources.yml", title=resources.get("title", "Resources"),
          description=plain_text(resources.get("intro"))[:200], nav="resources")
    write("code.html", "code.html", "content/data/code.yml", title="Code",
          description="Scientific software and computational tools I have written.", nav="code")
    write("cv.html", "cv.html", "content/data/cv.yml", title="CV", nav="cv")
    write("notes.html", "notes_index.html", "content/notes/", title="Notes",
          description=plain_text(site.get("notes_intro"))[:200], nav="notes")
    write("tags.html", "tags.html", "tags", title="Tags", description="Notes, resources and projects by topic.",
          nav="notes")
    write("search.html", "search.html", "search", title="Search", nav="")

    for n in notes:
        _current_source[0] = f"content/notes/{n['slug']}.md"
        body_html, toc = render_md(n["body"], toc=True)
        write(n["url"], "note.html", f"content/notes/{n['slug']}.md", title=n["title"],
              description=plain_text(n.get("summary")) or None, og_type="article",
              note=n, body_html=body_html, toc=toc if len(toc) >= 3 else [],
              related=related_notes(n, notes), nav="notes", lastmod=n["updated"] or n["date"],
              force_math=has_math(n["body"]))

    # --- old addresses keep working
    for old, new in (site.get("redirects") or {}).items():
        (OUT / old).write_text(
            f'<!DOCTYPE html><meta charset="utf-8"><title>Moved</title>'
            f'<link rel="canonical" href="{site["base_url"]}/{new}">'
            f'<meta http-equiv="refresh" content="0; url={new}">'
            f'<p>This page has moved to <a href="{new}">{new}</a>.</p>', encoding="utf-8")

    # --- search index (read by search.html; plain JSON, no server)
    index = [{"t": n["title"], "u": n["url"], "k": "Note · " + n["category"],
              "x": " ".join([plain_text(n.get("summary")), " ".join(n["tags"]), plain_text(n["body"])[:4000]])}
             for n in notes]
    for p in projects.get("projects", []):
        index.append({"t": plain_text(p["title"]), "u": f"projects.html#{p['slug']}", "k": "Project",
                      "x": " ".join(plain_text(p.get(f)) for f in ("summary", "question", "approach", "status_text"))
                      + " " + " ".join(p.get("methods") or []) + " " + " ".join(p.get("tags") or [])})
    for cat in resources.get("categories", []):
        for r in cat.get("items", []):
            index.append({"t": plain_text(r["title"]), "u": f"resources.html#{cat['id']}",
                          "k": "Resource · " + cat["name"],
                          "x": " ".join([plain_text(r.get("by")), plain_text(r.get("note")), " ".join(r.get("tags") or [])])})
    for sec in pubs.get("sections", []):
        for p in sec.get("items") or []:
            index.append({"t": plain_text(p["title"]), "u": "papers.html", "k": "Paper · " + sec["title"],
                          "x": plain_text(p.get("authors")) + " " + plain_text(p.get("description"))})
    for th in research.get("themes", []):
        index.append({"t": th["title"], "u": f"research.html#{th['id']}", "k": "Research",
                      "x": plain_text(th.get("question")) + " " + plain_text(th.get("summary"))})
    (OUT / "search-index.json").write_text(json.dumps(index, ensure_ascii=False), encoding="utf-8")

    # --- RSS feed of notes
    def rfc822(d):
        return format_datetime(dt.datetime.combine(d or site["built"], dt.time(12), dt.timezone.utc))

    items = "".join(
        f"<item><title>{html.escape(n['title'])}</title><link>{site['base_url']}/{n['url']}</link>"
        f"<guid>{site['base_url']}/{n['url']}</guid><pubDate>{rfc822(n['date'])}</pubDate>"
        f"<category>{html.escape(n['category'])}</category>"
        f"<description>{html.escape(plain_text(n.get('summary')))}</description></item>"
        for n in notes[:30])
    (OUT / "feed.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n<rss version="2.0" xmlns:atom="http://www.w3.org/2005/Atom">'
        f"<channel><title>{html.escape(site['short_name'])}: notes</title><link>{site['base_url']}/notes.html</link>"
        f'<atom:link href="{site["base_url"]}/feed.xml" rel="self" type="application/rss+xml"/>'
        f"<description>{html.escape(plain_text(site.get('notes_intro')))}</description>"
        f"<language>en</language><lastBuildDate>{rfc822(site['built'])}</lastBuildDate>{items}</channel></rss>\n",
        encoding="utf-8")

    # --- sitemap and robots.txt
    urls = "".join(f"<url><loc>{u}</loc>" + (f"<lastmod>{d.isoformat()}</lastmod>" if d else "") + "</url>"
                   for u, d in pages if not u.endswith("search.html"))
    (OUT / "sitemap.xml").write_text(
        '<?xml version="1.0" encoding="utf-8"?>\n'
        f'<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">{urls}</urlset>\n', encoding="utf-8")
    (OUT / "robots.txt").write_text(f"User-agent: *\nAllow: /\n\nSitemap: {site['base_url']}/sitemap.xml\n",
                                    encoding="utf-8")

    print(f"Built {OUT}/  ({len(notes)} notes, {len(tags)} tags, {len(pages)} pages)")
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
    try:
        http.server.ThreadingHTTPServer(("", 8000), handler).serve_forever()
    except KeyboardInterrupt:
        print("\nStopped.")


if __name__ == "__main__":
    build()
    if "--serve" in sys.argv:
        serve()
