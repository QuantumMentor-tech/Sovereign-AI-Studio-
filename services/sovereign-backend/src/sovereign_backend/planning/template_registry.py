"""
Static deterministic planning template registry (Step 45).
"""
from __future__ import annotations

from sovereign_backend.planning.templates.business import BUSINESS_TEMPLATE_STEPS
from sovereign_backend.planning.templates.coding import CODING_TEMPLATE_STEPS
from sovereign_backend.planning.templates.dataset_work import DATASET_WORK_TEMPLATE_STEPS
from sovereign_backend.planning.templates.model_development import MODEL_DEV_TEMPLATE_STEPS
from sovereign_backend.planning.templates.research import RESEARCH_TEMPLATE_STEPS
from sovereign_backend.planning.templates.seo import SEO_TEMPLATE_STEPS
from sovereign_backend.planning.templates.writing import WRITING_TEMPLATE_STEPS

TEMPLATE_MAP: dict[str, list[dict[str, object]]] = {
    "coding": CODING_TEMPLATE_STEPS,
    "writing": WRITING_TEMPLATE_STEPS,
    "editing": WRITING_TEMPLATE_STEPS,
    "summarization": WRITING_TEMPLATE_STEPS,
    "research": RESEARCH_TEMPLATE_STEPS,
    "planning": BUSINESS_TEMPLATE_STEPS,
    "project-management": BUSINESS_TEMPLATE_STEPS,
    "business-communication": BUSINESS_TEMPLATE_STEPS,
    "email-assistance": BUSINESS_TEMPLATE_STEPS,
    "seo-marketing": SEO_TEMPLATE_STEPS,
    "model-development": MODEL_DEV_TEMPLATE_STEPS,
    "dataset-work": DATASET_WORK_TEMPLATE_STEPS,
}


def get_template_for_intent(intent: str) -> list[dict[str, object]]:
    return TEMPLATE_MAP.get(intent, WRITING_TEMPLATE_STEPS)
