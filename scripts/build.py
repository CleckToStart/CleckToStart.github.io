"""Build the Chinese and English GitHub Pages site."""

import os
import re
import shutil
from collections import defaultdict
from pathlib import Path
from urllib.parse import urlsplit

import bibtexparser
import markdown
import yaml
from bibtexparser.bparser import BibTexParser
from bibtexparser.bwriter import BibTexWriter
from jinja2 import Environment, FileSystemLoader, select_autoescape
from markupsafe import Markup


ROOT = Path(__file__).resolve().parents[1]
OUTPUT = ROOT / "_site"
LANGUAGES = ("zh", "en")
PAGES = {"about": "", "publications": "publications", "projects": "projects",
         "experience": "experience", "notes": "notes", "cv": "cv"}


def read_yaml(path):
    return yaml.safe_load(path.read_text(encoding="utf-8"))


def read_markdown(path):
    source = path.read_text(encoding="utf-8")
    if not source.startswith("---\n"):
        raise ValueError(f"Missing YAML front matter in {path}")
    _, metadata, body = source.split("---\n", 2)
    sections = re.split(r"^## (zh|en)\s*$", body, flags=re.MULTILINE)
    content = dict(zip(sections[1::2], sections[2::2]))
    if sections[0].strip():
        content.setdefault("zh", sections[0])
    return {**(yaml.safe_load(metadata) or {}), "body": content}


def collection(folder):
    items = []
    for path in (ROOT / folder).glob("*.md"):
        item = read_markdown(path)
        if item.get("draft"):
            continue
        slug = str(item.get("slug") or path.stem)
        if not re.fullmatch(r"[a-z0-9]+(?:-[a-z0-9]+)*", slug):
            raise ValueError(f"Use a lowercase, hyphenated slug in {path}")
        file_date = re.match(r"^\d{4}-\d{2}-\d{2}", path.stem)
        item.update(slug=slug, date=str(item.get("date") or (file_date[0] if file_date else "")))
        items.append(item)
    return sorted(items, key=lambda item: item["date"], reverse=True)


def localized(value, lang):
    if isinstance(value, dict):
        return value.get(lang) or value.get("en") or value.get("zh") or ""
    return value or ""


def render_markdown(value):
    return Markup(markdown.markdown(value, extensions=["extra", "sane_lists"]))


def selected(value):
    return str(value).lower() in {"true", "yes", "1"}


def site_path(lang, route):
    return "/".join(part for part in ("en" if lang == "en" else "", route) if part)


def relative_url(source, target):
    target = target.strip("/")
    prefix = "../" * len(source.split("/")) if source else ""
    return prefix + (target + "/" if target else "") or "./"


def asset_url(route, value):
    if not value:
        return ""
    value = str(value)
    parts = urlsplit(value)
    if parts.scheme in {"http", "https", "mailto"}:
        return value
    if parts.scheme or parts.netloc or not parts.path:
        return ""
    path = parts.path.lstrip("/")
    if not path.startswith("assets/") or ".." in Path(path).parts or "\\" in path:
        return ""
    if not (ROOT / path).is_file():
        return ""
    url = ("../" * len(route.split("/")) if route else "") + path
    return url + (f"?{parts.query}" if parts.query else "") + (f"#{parts.fragment}" if parts.fragment else "")


def bibliography():
    source = ROOT / "_bibliography" / "papers.bib"
    parser = BibTexParser(common_strings=True)
    parser.ignore_nonstandard_types = False
    with source.open(encoding="utf-8") as stream:
        entries = bibtexparser.load(stream, parser=parser).entries
    papers = []
    internal = {"title_zh", "abstract_zh", "keywords_zh", "topics", "selected", "pdf", "code", "teaser"}
    for entry in entries:
        citation = bibtexparser.bibdatabase.BibDatabase()
        citation.entries = [{key: value for key, value in entry.items() if key not in internal}]
        paper = {**entry, "key": entry["ID"], "bibtex": BibTexWriter().write(citation).strip()}
        paper["title"] = {"zh": entry.get("title_zh"), "en": entry.get("title", entry["ID"])}
        paper["summary"] = {"zh": entry.get("abstract_zh"), "en": entry.get("abstract")}
        kw_en = [item.strip() for item in re.split(r"[,;]", entry.get("keywords", "")) if item.strip()]
        kw_zh = [item.strip() for item in re.split(r"[,;，；]", entry.get("keywords_zh", "")) if item.strip()] or kw_en
        paper["keywords"] = {"zh": kw_zh, "en": kw_en}
        paper["year"] = entry.get("year") or ""
        paper["venue"] = entry.get("journal") or entry.get("booktitle") or entry.get("publisher")
        papers.append(paper)
    return sorted(papers, key=lambda item: item["year"], reverse=True)


def build():
    config = read_yaml(ROOT / "_config.yml")
    pages = {key: read_markdown(ROOT / "_pages" / f"{key}.md") for key in PAGES}
    projects = collection("_projects")
    notes = collection("_posts")
    news = collection("_news")
    experience = sorted(read_yaml(ROOT / "_data" / "experience.yml") or [],
                        key=lambda item: str(item.get("start") or ""), reverse=True)
    papers = bibliography()
    groups = defaultdict(list)
    for paper in papers:
        groups[paper["year"]].append(paper)
    site_url = (config.get("site_url") or os.environ.get("PAGES_SITE_URL") or "").rstrip("/")

    environment = Environment(loader=FileSystemLoader(ROOT / "_templates"),
                              autoescape=select_autoescape(["html"]), trim_blocks=True,
                              lstrip_blocks=True)
    environment.filters.update(local=localized, markdown=render_markdown)
    template = environment.get_template("site.html")
    if OUTPUT.exists():
        shutil.rmtree(OUTPUT)
    shutil.copytree(ROOT / "assets", OUTPUT / "assets", ignore=shutil.ignore_patterns(".gitkeep"))
    (OUTPUT / ".nojekyll").touch()

    for lang in LANGUAGES:
        other = "en" if lang == "zh" else "zh"

        def write(page, route, detail=None):
            current = site_path(lang, route)

            def href(key, slug=""):
                destination = "/".join(part for part in (PAGES[key], slug) if part)
                return relative_url(current, site_path(lang, destination))

            def absolute(language):
                path = site_path(language, route)
                return site_url + "/" + (path + "/" if path else "") if site_url else ""

            folder = OUTPUT / current
            folder.mkdir(parents=True, exist_ok=True)
            html = template.render(
                lang=lang, config=config, pages=pages, page=page, detail=detail, href=href,
                asset=lambda value: asset_url(current, value),
                alternate=relative_url(current, site_path(other, route)),
                canonical=absolute(lang), alternate_absolute=absolute(other), projects=projects,
                notes=notes, news=news[:4], experience=experience, groups=groups,
                selected_papers=[paper for paper in papers if selected(paper.get("selected"))][:3],
                selected_projects=[item for item in projects if selected(item.get("selected"))][:3],
            )
            (folder / "index.html").write_text(html, encoding="utf-8")

        for page, route in PAGES.items():
            write(page, route)
        for page, items in (("projects", projects), ("notes", notes)):
            slugs = set()
            for item in items:
                if item["slug"] in slugs:
                    raise ValueError(f"Duplicate {page} slug: {item['slug']}")
                slugs.add(item["slug"])
                write(page, f"{PAGES[page]}/{item['slug']}", item)
    print(f"Built {len(list(OUTPUT.rglob('index.html')))} pages in {OUTPUT}")


if __name__ == "__main__":
    build()
