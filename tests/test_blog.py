"""R17-R21, R24-R26: the blog index, the post pages, their images and the Atom feed, the
two posts migrated from Blogger, the ban on Blogger hosts and the ban on retired project
addresses.

Every check runs against the built site (tests/_site.py), so it sees what deploys.
"""

from __future__ import annotations

import datetime
import importlib.util
import re
import tomllib
from html.parser import HTMLParser
from pathlib import Path
from urllib.parse import urljoin, urlsplit

import pelican
import pytest
from _site import built_site
from defusedxml import ElementTree

ROOT = Path(__file__).resolve().parents[1]
POSTS_DIR = ROOT / "content/blog"
IMAGES_DIR = ROOT / "assets/img/blog"
MIGRATION_DIR = ROOT / "docs/blog-migration"
FEED_PREFIX = "https://bearingquest.com/blog/"
ATOM = "{http://www.w3.org/2005/Atom}"
MAX_RASTER_BYTES = 400 * 1024
# The posts first published on Blogger: slug, ISO date and the date as the page writes it.
MIGRATED = {
    "shifting-security-left": ("2026-10-28", "28 October 2026"),
    "building-risk-trainer": ("2026-10-11", "11 October 2026"),
}
# Images made with an AI tool, besides every file named "hero"; each needs a caption naming it.
AI_GENERATED_IMAGES = {"shift-left-six-stages.png", "separation-of-duties-workflow.jpg"}
# Images made with a tool other than Gemini, and the name their caption must carry.
IMAGE_TOOLS = {"im-not-the-owner-hero.png": "claude"}
BANNED_MEDIA_TAGS = {"audio", "video", "iframe", "embed", "object"}
BANNED_HOSTS = ("blogspot.com", "blogger.com", "googleusercontent.com")


def read_post(path: Path) -> dict[str, str]:
    """The metadata block (up to the first blank line) and the body of a post."""
    head, _, body = path.read_text(encoding="utf-8").partition("\n\n")
    post = {"body": body}
    for line in head.splitlines():
        key, _, value = line.partition(":")
        post[key.strip().lower()] = value.strip()
    return post


def posts() -> list[dict[str, str]]:
    found = [read_post(path) for path in sorted(POSTS_DIR.glob("*.md"))]
    assert found, "content/blog has no posts"
    return found


def blog_dir() -> Path:
    return built_site() / "blog"


def post_pages() -> list[Path]:
    return sorted(path for path in blog_dir().glob("*.html") if path.name != "index.html")


class Elements(HTMLParser):
    """Start tags with their attributes, plus each img's enclosing figcaption text."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.tags: list[tuple[str, dict[str, str | None]]] = []
        self.images: list[tuple[dict[str, str | None], str]] = []
        self._figure_images: list[dict[str, str | None]] = []
        self._caption: str | None = None
        self._in_figure = False

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        self.tags.append((tag, attributes))
        if tag == "figure":
            self._in_figure, self._figure_images = True, []
        elif tag == "img" and self._in_figure:
            self._figure_images.append(attributes)
        elif tag == "img":
            self.images.append((attributes, ""))
        elif tag == "figcaption":
            self._caption = ""

    def handle_data(self, data: str) -> None:
        if self._caption is not None:
            self._caption += data

    def handle_endtag(self, tag: str) -> None:
        if tag == "figcaption":
            for attributes in self._figure_images:
                self.images.append((attributes, self._caption or ""))
            self._figure_images, self._caption = [], None
        elif tag == "figure":
            for attributes in self._figure_images:
                self.images.append((attributes, ""))
            self._in_figure, self._figure_images = False, []


def parse(path: Path) -> Elements:
    parser = Elements()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser


def visible_text(path: Path) -> str:
    class Text(HTMLParser):
        def __init__(self) -> None:
            super().__init__(convert_charrefs=True)
            self.parts: list[str] = []

        def handle_data(self, data: str) -> None:
            self.parts.append(data)

    text = Text()
    text.feed(path.read_text(encoding="utf-8"))
    # Joined without a separator: an inline tag (code, strong) adds no space of its own,
    # and the newlines between blocks are already in the text nodes.
    return re.sub(r"\s+", " ", "".join(text.parts))


def test_r19_blog_images_have_alt_text_and_same_origin_sources() -> None:
    """R19: every img on a blog page has non-empty alt and a src under /assets/img/."""
    pages = [blog_dir() / "index.html", *post_pages()]
    assert len(pages) >= 2
    for page in pages:
        for tag, attrs in parse(page).tags:
            if tag != "img" or attrs.get("role") == "presentation":
                continue
            assert (attrs.get("alt") or "").strip(), f"{page.name}: img without alt: {attrs}"
            src = attrs.get("src") or ""
            assert src.startswith("/assets/img/"), f"{page.name}: img src outside assets/img: {src}"
            assert (built_site() / src.lstrip("/")).is_file(), f"{page.name}: {src} is missing"


def test_r19_raster_images_are_small_jpeg_or_png_with_dimensions() -> None:
    """R19: a raster image is a JPEG or PNG of 400 KB or less, with width and height set."""
    rasters = [p for p in IMAGES_DIR.iterdir() if p.suffix.lower() != ".svg"]
    assert rasters, "no raster image to check"
    for path in rasters:
        data = path.read_bytes()
        assert data.startswith((b"\xff\xd8\xff", b"\x89PNG\r\n\x1a\n")), (
            f"{path.name}: not JPEG/PNG"
        )
        assert len(data) <= MAX_RASTER_BYTES, f"{path.name}: {len(data)} bytes"
    used = set()
    for page in post_pages():
        for attrs, _ in parse(page).images:
            src = attrs.get("src") or ""
            if Path(src).suffix.lower() not in {".svg", ""}:
                used.add(Path(src).name)
                for dimension in ("width", "height"):
                    assert (attrs.get(dimension) or "").isdigit(), f"{src}: no {dimension}"
    assert used == {path.name for path in rasters}, (
        "a raster is unused, or one is not in assets/img/blog"
    )


def test_r19_ai_generated_images_have_a_caption_naming_the_tool() -> None:
    """R19: an image whose file name contains "hero", or that is listed in
    AI_GENERATED_IMAGES, has a visible figcaption naming the tool that made it: Gemini, or
    the tool IMAGE_TOOLS gives for that file."""
    seen = set()
    for page in post_pages():
        for attrs, caption in parse(page).images:
            name = Path(attrs.get("src") or "").name
            if "hero" in name.lower() or name in AI_GENERATED_IMAGES:
                seen.add(name)
                tool = IMAGE_TOOLS.get(name, "gemini")
                assert tool in caption.lower(), f"{page.name}: {name} caption: {caption!r}"
    assert seen >= AI_GENERATED_IMAGES, "a listed AI-generated image is not on any post"
    assert any("hero" in name for name in seen)


def test_r20_built_blog_has_only_the_index_the_posts_and_the_feed() -> None:
    """R20: no author, category, tag, archive or other output."""
    expected = {"index.html", "feed.xml", *(f"{post['slug']}.html" for post in posts())}
    found = {path.relative_to(blog_dir()).as_posix() for path in blog_dir().rglob("*")}
    assert found == expected


# The page parts that must match about.html: the head, the skip link and header, the footer.
def page_parts(path: Path) -> dict[str, str]:
    html = path.read_text(encoding="utf-8")
    url = "/" + path.relative_to(built_site()).as_posix()

    def absolute(match: re.Match[str]) -> str:
        target = match.group(2)
        if urlsplit(target).scheme or target.startswith("#"):
            return match.group(0)
        return f'{match.group(1)}="{urljoin(url, target)}"'

    html = re.sub(r'\b(href|src)="([^"]*)"', absolute, html).replace(' aria-current="page"', "")
    head = re.search(r"<head>.*?</head>", html, re.DOTALL)
    top = re.search(r"<body>.*?</header>", html, re.DOTALL)
    foot = re.search(r"<footer.*?</footer>", html, re.DOTALL)
    assert head and top and foot, path
    return {"head": head.group(0), "top": top.group(0), "footer": foot.group(0)}


FEED_LINK = re.compile(
    r'\n *<link rel="alternate" type="application/atom\+xml" title="Bearing Quest blog" '
    r'href="/blog/feed\.xml">'
)
PAGE_SPECIFIC = (
    re.compile(r"\n *<title>.*?</title>"),
    re.compile(r'\n *<meta name="description" content="[^"]*">'),
)


def test_r20_blog_pages_match_about_in_head_navigation_and_footer() -> None:
    """R20: same CSP, head, skip link, header, navigation and footer as about.html, apart
    from aria-current, the title, the description and the one feed link."""
    about = page_parts(built_site() / "about.html")
    for pattern in PAGE_SPECIFIC:
        assert pattern.search(about["head"])
    about_head = about["head"]
    for pattern in PAGE_SPECIFIC:
        about_head = pattern.sub("", about_head)
    assert not FEED_LINK.search(about_head)
    for page in [blog_dir() / "index.html", *post_pages()]:
        parts = page_parts(page)
        assert len(FEED_LINK.findall(parts["head"])) == 1, f"{page.name}: feed link"
        head = FEED_LINK.sub("", parts["head"])
        for pattern in PAGE_SPECIFIC:
            assert pattern.search(head), f"{page.name}: {pattern.pattern}"
            head = pattern.sub("", head)
        assert head == about_head, f"{page.name}: head differs from about.html"
        assert parts["top"] == about["top"], f"{page.name}: header or navigation differs"
        assert parts["footer"] == about["footer"], f"{page.name}: footer differs"
        assert '<a href="/blog/" aria-current="page">' not in parts["top"]
        raw = page.read_text(encoding="utf-8")
        assert raw.count('aria-current="page"') == 1
        assert re.search(r'<a href="/blog/" aria-current="page">Blog</a>', raw), page.name


def test_r20_uv_lock_and_pyproject_pin_pelican_4_12_0() -> None:
    """R20: Pelican is pinned in pyproject.toml and locked at 4.12.0 in uv.lock."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    versions = {pkg["name"]: pkg["version"] for pkg in lock["package"]}
    assert versions["pelican"] == "4.12.0"
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    assert "pelican==4.12.0" in project["dependency-groups"]["site"]
    assert "site" in project["tool"]["uv"]["default-groups"]


def test_r20_uv_lock_keeps_pygments_at_2_20_or_newer() -> None:
    """R20: pygments is locked at 2.20.0 or newer, which fixes PYSEC-2026-2987 (CVE-2026-4539,
    a ReDoS in the ADL lexer). Pelican 4.12.0 caps pygments below 2.20, so pyproject.toml's
    [tool.uv] override-dependencies must stay until a Pelican release lifts the cap."""
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    version = next(pkg["version"] for pkg in lock["package"] if pkg["name"] == "pygments")
    major, minor = (int(part) for part in version.split(".")[:2])
    assert (major, minor) >= (2, 20), f"pygments {version} has PYSEC-2026-2987"
    project = tomllib.loads((ROOT / "pyproject.toml").read_text(encoding="utf-8"))
    overrides = project["tool"]["uv"].get("override-dependencies", [])
    assert "pygments>=2.20.0" in overrides, "the pygments override is gone from pyproject.toml"


def test_r20_pyproject_keeps_the_uv_dependency_cooldown() -> None:
    """R20: [tool.uv] keeps exclude-newer = "7 days" (Semgrep rule
    package_managers.uv.uv-missing-dependency-cooldown) as its first key, with no opening
    square bracket on any line before it: the rule reads the table as text only up to the
    first such bracket and would flag a cooldown that comes after one. uv.lock records the
    7-day span, so a release younger than 7 days is never locked."""
    text = (ROOT / "pyproject.toml").read_text(encoding="utf-8")
    project = tomllib.loads(text)
    uv = project["tool"]["uv"]
    assert uv.get("exclude-newer") == "7 days", "the uv cooldown is gone"
    assert next(iter(uv)) == "exclude-newer", "exclude-newer must be the first key of [tool.uv]"
    lines = text.splitlines()
    table = lines.index("[tool.uv]")
    cooldown = next(n for n, line in enumerate(lines) if line.startswith("exclude-newer"))
    assert cooldown > table
    for line in lines[table + 1 : cooldown + 1]:
        assert "[" not in line, f"a [ before exclude-newer hides it from the Semgrep rule: {line}"
    lock = tomllib.loads((ROOT / "uv.lock").read_text(encoding="utf-8"))
    assert lock["options"]["exclude-newer-span"] == "P7D"


def test_r17_index_lists_every_post_newest_first_and_every_page_is_listed() -> None:
    """R17: each post, the migrated ones included, is on the index with title, date and
    summary, newest first, and each built post page is listed; nothing follows the list
    (no Blogger list) and the only external links are the footer's two profiles."""
    index = blog_dir() / "index.html"
    html = index.read_text(encoding="utf-8")
    listed = re.findall(r'<h3><a href="/blog/([^"]+)">', html)
    ordered = sorted(posts(), key=lambda post: post["date"], reverse=True)
    assert listed == [f"{post['slug']}.html" for post in ordered]
    assert sorted(listed) == [page.name for page in post_pages()]
    assert {f"{slug}.html" for slug in MIGRATED} <= set(listed)
    text = visible_text(index)
    for post in ordered:
        assert post["title"] in text
        assert post["summary"] in text
        assert re.search(rf'<time datetime="{post["date"]}"', html)
    assert "Earlier posts" not in text
    # Parsed, not substring-matched: the index's only external links are the footer profiles.
    external = [
        urlsplit(href)
        for href in re.findall(r'href="([^"]+)"', html)
        if urlsplit(href).scheme or urlsplit(href).netloc
    ]
    profiles = {"https://github.com/BearingQuest", "https://www.linkedin.com/in/dustenharrison"}
    other = [url.geturl() for url in external if url.geturl() not in profiles]
    assert other == []


def inline_text(item: str) -> str:
    """One block's words: inline HTML tags, link targets, emphasis marks and code-span
    backticks removed."""
    item = re.sub(r"<[^>]+>", "", item)
    item = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", item)
    # Emphasis marks go; a * inside an inline code span is text and stays.
    spans = re.split(r"(`[^`]*`)", item)
    item = "".join(
        span.strip("`") if span.startswith("`") else span.replace("*", "") for span in spans
    )
    return re.sub(r"\s+", " ", item)


def is_table_rule(line: str) -> bool:
    return bool(re.fullmatch(r"\s*\|[\s:|-]+\|?\s*", line)) and "-" in line


def paragraphs(body: str) -> list[str]:
    """The text blocks of a post body: paragraphs, list items and table cells, inline markup
    removed."""
    blocks = []
    for block in re.split(r"\n\s*\n", body):
        block = block.strip()
        if not block or block.startswith(("#", "<")):
            continue
        if block.startswith("```"):
            # A fenced code sample is literal text: its backticks, dashes and stars stay.
            blocks.append(re.sub(r"\s+", " ", "\n".join(block.splitlines()[1:-1])).strip())
            continue
        if block.startswith("|"):
            for row in block.splitlines():
                if not is_table_rule(row):
                    blocks.extend(inline_text(cell.strip()) for cell in row.strip("| ").split("|"))
            continue
        for item in re.split(r"\n(?=- |\d+\. )", block):
            item = re.sub(r"^(?:- |\d+\. )", "", item.strip())
            blocks.append(inline_text(item))
    return blocks


def test_r18_every_paragraph_of_each_post_is_in_its_built_page() -> None:
    """R18: the built post page shows each paragraph of the approved Markdown."""
    for post in posts():
        text = visible_text(blog_dir() / f"{post['slug']}.html")
        blocks = paragraphs(post["body"])
        assert len(blocks) > 10
        for block in blocks:
            assert block in text, f"{post['slug']}: missing from the page: {block[:80]}"
        assert re.sub(r"\s+", " ", post["title"]) in text


def test_r18_every_post_page_shows_its_publication_date() -> None:
    """R18: each built post page shows the date from its front matter in a <time> element,
    written as d Month yyyy."""
    for post in posts():
        when = datetime.date.fromisoformat(post["date"])
        shown = f"{when.day} {when:%B} {when.year}"
        html = (blog_dir() / f"{post['slug']}.html").read_text(encoding="utf-8")
        assert f'<time datetime="{post["date"]}">{shown}</time>' in html, post["slug"]


def test_r21_feed_is_atom_with_absolute_blog_links() -> None:
    """R21: feed.xml is Atom, parsed with defusedxml (no entity expansion), and every link
    starts with https://bearingquest.com/blog/."""
    root = ElementTree.fromstring((blog_dir() / "feed.xml").read_bytes())
    assert root.tag == f"{ATOM}feed"
    links = [link.get("href", "") for link in root.iter(f"{ATOM}link")]
    assert links
    for href in links:
        assert href.startswith(FEED_PREFIX), href
    entries = root.findall(f"{ATOM}entry")
    assert len(entries) == len(posts())
    for entry in entries:
        assert entry.find(f"{ATOM}title") is not None
        assert entry.find(f"{ATOM}updated") is not None
        assert entry.find(f"{ATOM}id") is not None


VOID_TAGS = {"area", "base", "br", "col", "embed", "hr", "img", "input", "link", "meta", "source"}


class Structure(HTMLParser):
    """Each h1, h2 and figure with its class, whether the element with class "post" encloses
    it, and the attributes of the img inside the figure."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self._stack: list[tuple[str, bool]] = []
        self.found: list[dict[str, object]] = []
        self._figure: dict[str, object] | None = None

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        attributes = dict(attrs)
        classes = (attributes.get("class") or "").split()
        in_post = any(is_post for _, is_post in self._stack)
        if tag in {"h1", "h2", "figure"}:
            self._figure = {"tag": tag, "classes": classes, "in_post": in_post, "img": None}
            self.found.append(self._figure)
        elif tag == "img" and self._figure is not None and self._figure["img"] is None:
            self._figure["img"] = attributes
        if tag not in VOID_TAGS:
            self._stack.append((tag, "post" in classes))

    def handle_endtag(self, tag: str) -> None:
        while self._stack:
            if self._stack.pop()[0] == tag:
                break


def structure(path: Path) -> list[dict[str, object]]:
    parser = Structure()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.found


def test_r17_post_headings_and_figures_are_inside_the_post_element() -> None:
    """R17: on each built post page the one h1, every h2 and every figure sit inside the
    element with class "post", so the .post rules in site.css apply to them."""
    for page in post_pages():
        found = structure(page)
        assert [item["tag"] for item in found].count("h1") == 1, page.name
        assert any(item["tag"] == "h2" for item in found), page.name
        for item in found:
            assert item["in_post"], f"{page.name}: {item['tag']} is outside .post"


def test_r19_post_hero_figure_has_the_hero_class_and_keeps_its_dimensions() -> None:
    """R19: the figure holding a hero image has class post-hero (the banner-strip rule),
    and its img keeps numeric width and height attributes."""
    seen = 0
    for page in post_pages():
        for item in structure(page):
            img = item["img"]
            if item["tag"] == "figure" and isinstance(img, dict) and "hero" in (img["src"] or ""):
                seen += 1
                assert "post-hero" in item["classes"], f"{page.name}: hero figure has no post-hero"
                for dimension in ("width", "height"):
                    assert (img.get(dimension) or "").isdigit(), f"{page.name}: hero {dimension}"
    assert seen


def test_r21_feed_entries_carry_the_summary_and_no_full_content() -> None:
    """R21: every Atom entry has title, link, id, dates, author and a non-empty summary,
    and no content element, so images and markup stay out of feed readers."""
    root = ElementTree.fromstring((blog_dir() / "feed.xml").read_bytes())
    entries = root.findall(f"{ATOM}entry")
    assert len(entries) == len(posts())
    summaries = {post["summary"] for post in posts()}
    for entry in entries:
        for name in ("title", "link", "id", "published", "updated"):
            assert entry.find(f"{ATOM}{name}") is not None, name
        assert (entry.findtext(f"{ATOM}author/{ATOM}name") or "").strip()
        summary = re.sub(r"</?p>", "", entry.findtext(f"{ATOM}summary") or "").strip()
        assert summary in summaries
        assert entry.find(f"{ATOM}content") is None


def test_r21_post_titles_are_plain_text() -> None:
    """R21: no post title has a tag, an entity or repeated whitespace, so the feed can use the
    title as is, which is what Markup(title).striptags() would return (Semgrep alert 11)."""
    for post in posts():
        title = post["title"]
        assert not re.search(r"[<>&]|\s{2}", title), f"{post['slug']}: {title!r}"


def load_atom_summary() -> None:
    spec = importlib.util.spec_from_file_location(
        "atom_summary_copy", ROOT / "plugins/atom_summary.py"
    )
    assert spec is not None
    assert spec.loader is not None
    spec.loader.exec_module(importlib.util.module_from_spec(spec))


def test_r21_atom_summary_plugin_refuses_any_other_pelican_version(
    monkeypatch: pytest.MonkeyPatch,
) -> None:
    """R21: plugins/atom_summary.py copies a Pelican 4.12.0 method, so importing it under
    another Pelican version raises and names both versions; under 4.12.0 it loads."""
    load_atom_summary()
    monkeypatch.setattr(pelican, "__version__", "4.12.1")
    with pytest.raises(RuntimeError, match=r"4\.12\.0.*4\.12\.1"):
        load_atom_summary()


def markdown_text(body: str) -> str:
    """The words of a post body in reading order, as one line: raw HTML tags, heading marks,
    list bullets, table rules and pipes, emphasis marks, code-span backticks and link targets
    removed."""
    lines = []
    for line in re.sub(r"<[^>]+>", "", body).splitlines():
        if is_table_rule(line):
            continue
        line = re.sub(r"^\s*(?:#+ |- |\d+\. )", "", line)
        cells = line.strip("| ").split("|") if line.lstrip().startswith("|") else [line]
        lines.extend(inline_text(cell.strip()) for cell in cells)
    return re.sub(r"\s+", " ", " ".join(lines)).strip()


def blogger_text(slug: str) -> list[str]:
    """The post's original text, one block per line, as extracted from the Blogger export."""
    path = MIGRATION_DIR / f"{slug}-blogger.txt"
    return [
        re.sub(r"\s+", " ", line).strip()
        for line in path.read_text(encoding="utf-8").splitlines()
        if line.strip()
    ]


def change_rows(slug: str) -> list[tuple[str, str]]:
    """The (before, after) pairs listed for a post in the first table of changes.md. The
    second table, under its own heading, lists titles and link targets, which aren't body
    text."""
    text = (MIGRATION_DIR / "changes.md").read_text(encoding="utf-8").split("\n## ")[0]
    rows = []
    for line in text.splitlines():
        cells = [cell.strip() for cell in line.strip().strip("|").split("|")]
        if len(cells) == 4 and cells[0] == slug:
            rows.append((cells[1], cells[2]))
    return rows


def test_r24_every_original_paragraph_is_in_the_post_or_listed_in_changes() -> None:
    """R24: each line of <slug>-blogger.txt is in the post's Markdown, or becomes so when the
    before-to-after rows of changes.md for that post are applied to it (an empty result is a
    removal); every before is in the original and every after is in the post."""
    by_slug = {post["slug"]: post for post in posts()}
    for slug in MIGRATED:
        text = markdown_text(by_slug[slug]["body"])
        original = blogger_text(slug)
        rows = change_rows(slug)
        assert len(original) > 50 and rows, slug
        for line in original:
            fixed = line
            for before, after in rows:
                if before:
                    fixed = fixed.replace(before, after)
            fixed = re.sub(r"\s+", " ", fixed).strip()
            assert not fixed or fixed in text, (
                f"{slug}: changed or missing, not in changes.md: {line[:80]}"
            )
        for before, after in rows:
            assert not before or any(before in line for line in original), f"{slug}: {before[:60]}"
            assert not after or after in text, f"{slug}: {after[:60]}"


def test_r24_migrated_posts_show_their_original_date_and_the_blogger_line() -> None:
    """R24: each migrated post's page shows its original Blogger date, and the line
    "Originally published on Blogger on <date>" comes after it."""
    by_slug = {post["slug"]: post for post in posts()}
    for slug, (iso, human) in MIGRATED.items():
        assert by_slug[slug]["date"] == iso
        html = (blog_dir() / f"{slug}.html").read_text(encoding="utf-8")
        date = re.search(rf'<time datetime="{iso}">{human}</time>', html)
        line = re.search(
            rf"Originally published on Blogger on {human}",
            visible_text(blog_dir() / f"{slug}.html"),
        )
        assert date and line, slug
        assert html.index(date.group(0)) < html.index(f"Originally published on Blogger on {human}")


def test_r24_no_post_has_audio_video_or_embedded_content() -> None:
    """R24: no built post has an <audio>, <video>, <iframe>, <embed> or <object> (the tag
    Blogger used for its player)."""
    assert post_pages()
    for page in post_pages():
        found = {tag for tag, _ in parse(page).tags} & BANNED_MEDIA_TAGS
        assert not found, f"{page.name}: {sorted(found)}"


class Targets(HTMLParser):
    """Every href, src and srcset URL in a piece of HTML."""

    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.urls: list[str] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        for name, value in attrs:
            if not value:
                continue
            if name in {"href", "src"}:
                self.urls.append(value)
            elif name == "srcset":
                self.urls.extend(part.split()[0] for part in value.split(",") if part.strip())


def page_targets(path: Path) -> list[str]:
    parser = Targets()
    parser.feed(path.read_text(encoding="utf-8"))
    return parser.urls


def feed_targets(path: Path) -> list[str]:
    """The Atom links, plus the URLs in any HTML an entry carries as escaped text."""
    urls = []
    for element in ElementTree.fromstring(path.read_bytes()).iter():
        if element.tag == f"{ATOM}link":
            urls.append(element.get("href", ""))
        elif element.text and "<" in element.text:
            parser = Targets()
            parser.feed(element.text)
            urls.extend(parser.urls)
    return urls


def is_banned_host(url: str) -> bool:
    host = (urlsplit(url.strip()).hostname or "").lower()
    return any(host == banned or host.endswith(f".{banned}") for banned in BANNED_HOSTS)


def test_r25_no_page_post_or_feed_links_to_or_loads_from_blogger_hosts() -> None:
    """R25: every href and src in every built page, post and the feed has a host that is not,
    and does not end with, blogspot.com, blogger.com or googleusercontent.com."""
    targets = {
        page.relative_to(built_site()).as_posix(): page_targets(page)
        for page in sorted(built_site().rglob("*.html"))
    }
    targets["blog/feed.xml"] = feed_targets(blog_dir() / "feed.xml")
    assert sum(len(urls) for urls in targets.values()) > 50
    for name, urls in targets.items():
        banned = [url for url in urls if is_banned_host(url)]
        assert not banned, f"{name}: {banned}"


RETIRED_ADDRESSES = ("cloudfront.net", "github.com/dustenatx")


def test_r26_no_retired_project_addresses() -> None:
    """R26: no built page, post or the feed contains a retired project address
    (`cloudfront.net` or `github.com/dustenatx`), in a link target or in the text."""
    files = {
        page.relative_to(built_site()).as_posix(): page
        for page in sorted(built_site().rglob("*.html"))
    }
    files["blog/feed.xml"] = blog_dir() / "feed.xml"
    assert len(files) > 5
    for name, path in files.items():
        text = path.read_text(encoding="utf-8").lower()
        found = [address for address in RETIRED_ADDRESSES if address in text]
        assert not found, f"{name}: {found}"


def test_r14_code_samples_wrap_and_use_theme_tokens() -> None:
    """R14: a code sample in a post wraps instead of scrolling sideways, and takes its
    colours from the tokens, so it follows both themes."""
    css = (ROOT / "assets/css/site.css").read_text(encoding="utf-8")
    match = re.search(r"^\.post pre \{([^}]*)\}", css, re.MULTILINE)
    assert match, "site.css has no .post pre rule"
    assert "white-space: pre-wrap;" in match.group(1)
    assert "background: var(--surface);" in match.group(1)
    assert "overflow" not in match.group(1)
