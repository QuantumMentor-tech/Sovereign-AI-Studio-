"""
Topic-cluster helper for Step 69.
"""
from __future__ import annotations

import uuid
from datetime import datetime, timezone
from typing import Any


def build_topic_cluster(
    project_id: str, pillar_topic: str, supporting_topics: list[str]
) -> dict[str, Any]:
    return {
        "topic_cluster_id": f"mtc-{uuid.uuid4().hex[:12]}",
        "project_id": project_id,
        "pillar_topic": pillar_topic,
        "supporting_topics": supporting_topics,
        "revision": 1,
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
