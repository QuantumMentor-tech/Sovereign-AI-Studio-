"""
Citation formatting and validation for Step 55 (plain and markdown styles).
Never fabricates missing author, publisher, or published_at fields.
"""
from __future__ import annotations

from sovereign_backend.research_tools.models import CITATION_STYLES, ResearchCitationRecord, ResearchSourceRecord


def format_citation_text(cit: ResearchCitationRecord) -> str:
    author = cit.author_display or "unknown"
    title = cit.title or cit.display_url
    publisher = cit.publisher or "unknown"
    pub_date = cit.published_at or "unknown"
    if cit.citation_style == "markdown":
        return (
            f"- **{title}** — {author} ({publisher}, published: {pub_date}). "
            f"Retrieved {cit.retrieved_at} from [{cit.display_url}]({cit.display_url})"
        )
    return (
        f"{author}. \"{title}\". {publisher}, published: {pub_date}. "
        f"Retrieved {cit.retrieved_at} from {cit.display_url}"
    )


def build_citation_record(
    *,
    citation_id: str,
    source: ResearchSourceRecord,
    style: str,
    locator: str = "",
    created_at: str,
) -> ResearchCitationRecord:
    if style not in CITATION_STYLES:
        raise ValueError(f"Unsupported citation style '{style}'. Must be one of {sorted(CITATION_STYLES)}.")
    rec = ResearchCitationRecord(
        citation_id=citation_id,
        source_id=source.source_id,
        citation_style=style,
        author_display=source.author or "unknown",
        title=source.title or source.hostname,
        publisher=source.hostname or "unknown",
        published_at=source.published_at,
        retrieved_at=source.retrieved_at,
        display_url=source.display_url,
        locator=locator[:200],
        created_at=created_at,
    )
    rec.formatted_text = format_citation_text(rec)
    return rec
