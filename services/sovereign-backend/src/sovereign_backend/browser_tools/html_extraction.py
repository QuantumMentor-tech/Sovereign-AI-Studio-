"""
Non-executing HTML metadata, structure, and link parser for Step 55.
"""
from __future__ import annotations

from dataclasses import dataclass, field
from html.parser import HTMLParser

from sovereign_backend.browser_tools.models import MAX_LINKS_PER_PAGE, MAX_TITLE_LENGTH


@dataclass
class ExtractedLinkRaw:
    href: str
    text: str
    rel: str = ""


@dataclass
class HtmlParseResult:
    title: str
    description: str
    canonical_url: str | None
    language: str | None
    author: str
    published_at: str | None
    modified_at: str | None
    blocks: list[tuple[str, str]] = field(default_factory=list)
    links: list[ExtractedLinkRaw] = field(default_factory=list)


_SKIP_TAGS = frozenset({"script", "style", "noscript", "template", "iframe", "object", "embed", "svg"})
_BLOCK_TAGS = frozenset({"h1", "h2", "h3", "h4", "h5", "h6", "p", "li", "td", "th", "blockquote"})


class _SafeHtmlParser(HTMLParser):
    def __init__(self) -> None:
        super().__init__(convert_charrefs=True)
        self.skip_depth = 0
        self.in_title = False
        self.title_parts: list[str] = []
        self.description = ""
        self.canonical_url: str | None = None
        self.language: str | None = None
        self.author = "unknown"
        self.published_at: str | None = None
        self.modified_at: str | None = None

        self._cur_block_tag: str | None = None
        self._cur_block_parts: list[str] = []
        self.blocks: list[tuple[str, str]] = []

        self._cur_link_href: str | None = None
        self._cur_link_rel: str = ""
        self._cur_link_parts: list[str] = []
        self.links: list[ExtractedLinkRaw] = []

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        t = tag.lower()
        attr_map = {k.lower(): (v or "") for k, v in attrs}

        if t == "html" and attr_map.get("lang"):
            self.language = attr_map["lang"][:32]

        if t in _SKIP_TAGS:
            self.skip_depth += 1
            return
        if self.skip_depth > 0:
            return

        if t == "title":
            self.in_title = True
        elif t == "meta":
            name = (attr_map.get("name") or attr_map.get("property") or "").lower()
            content = attr_map.get("content", "").strip()
            if content:
                if name in {"description", "og:description"} and not self.description:
                    self.description = content[:1000]
                elif name == "author" and self.author == "unknown":
                    self.author = content[:200]
                elif name in {"article:published_time", "published_time", "date"} and not self.published_at:
                    self.published_at = content[:100]
                elif name in {"article:modified_time", "modified_time", "last-modified"} and not self.modified_at:
                    self.modified_at = content[:100]
        elif t == "link":
            rel = attr_map.get("rel", "").lower()
            href = attr_map.get("href", "").strip()
            if "canonical" in rel and href and not self.canonical_url:
                self.canonical_url = href[:2048]
        elif t == "a" and len(self.links) < MAX_LINKS_PER_PAGE:
            href = attr_map.get("href", "").strip()
            if href:
                self._cur_link_href = href
                self._cur_link_rel = attr_map.get("rel", "").lower()
                self._cur_link_parts = []
        elif t in _BLOCK_TAGS:
            self._cur_block_tag = t
            self._cur_block_parts = []

    def handle_endtag(self, tag: str) -> None:
        t = tag.lower()
        if t in _SKIP_TAGS and self.skip_depth > 0:
            self.skip_depth -= 1
            return
        if self.skip_depth > 0:
            return

        if t == "title":
            self.in_title = False
        elif t == "a" and self._cur_link_href is not None:
            txt = " ".join("".join(self._cur_link_parts).split())[:300]
            self.links.append(ExtractedLinkRaw(href=self._cur_link_href, text=txt, rel=self._cur_link_rel))
            self._cur_link_href = None
            self._cur_link_parts = []
        elif t == self._cur_block_tag:
            txt = " ".join("".join(self._cur_block_parts).split())
            if txt:
                self.blocks.append((t, txt))
            self._cur_block_tag = None
            self._cur_block_parts = []

    def handle_data(self, data: str) -> None:
        if self.skip_depth > 0:
            return
        if self.in_title:
            self.title_parts.append(data)
        if self._cur_link_href is not None:
            self._cur_link_parts.append(data)
        if self._cur_block_tag is not None:
            self._cur_block_parts.append(data)


def parse_html_document(html_text: str) -> HtmlParseResult:
    parser = _SafeHtmlParser()
    parser.feed(html_text)
    parser.close()
    title = " ".join("".join(parser.title_parts).split())[:MAX_TITLE_LENGTH]
    return HtmlParseResult(
        title=title,
        description=parser.description,
        canonical_url=parser.canonical_url,
        language=parser.language,
        author=parser.author,
        published_at=parser.published_at,
        modified_at=parser.modified_at,
        blocks=parser.blocks,
        links=parser.links,
    )
