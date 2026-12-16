"""Aggregates all API routers — Step 34 (updated)."""
from fastapi import FastAPI
from sovereign_backend.api.routes.health import liveness_router, readiness_router
from sovereign_backend.api.routes.metadata import metadata_router
from sovereign_backend.api.routes.tasks import tasks_router
from sovereign_backend.api.routes.jobs import jobs_router
from sovereign_backend.api.routes.job_events import job_events_router
from sovereign_backend.api.routes.health_details import health_details_router
from sovereign_backend.api.routes.profile import profile_router
from sovereign_backend.api.routes.preferences import preferences_router
from sovereign_backend.api.routes.projects import projects_router
from sovereign_backend.api.routes.workspaces import workspaces_router
from sovereign_backend.api.routes.registry_models import registry_models_router
from sovereign_backend.api.routes.registry_datasets import registry_datasets_router
from sovereign_backend.api.routes.registry_artifacts import registry_artifacts_router
from sovereign_backend.api.routes.database_schema import database_schema_router
from sovereign_backend.api.routes.backup_recovery import backup_recovery_router
from sovereign_backend.api.routes.hardware import hardware_router
from sovereign_backend.api.routes.model_discovery import model_discovery_router
from sovereign_backend.api.routes.runtime import runtime_router
from sovereign_backend.api.routes.model_profiles import model_profiles_router
from sovereign_backend.api.routes.prompt_templates import prompt_templates_router
from sovereign_backend.api.routes.generation_presets import generation_presets_router
from sovereign_backend.api.routes.generation_sessions import generation_sessions_router
from sovereign_backend.api.routes.generation_streaming import generation_streaming_router
from sovereign_backend.api.routes.benchmarking import benchmarking_router
from sovereign_backend.api.routes.providers import providers_router
from sovereign_backend.api.routes.compatible_providers import compatible_providers_router
from sovereign_backend.api.routes.provider_security import provider_security_router
from sovereign_backend.api.routes.task_routing import task_routing_router
from sovereign_backend.api.routes.git_tools import git_tools_router
from sovereign_backend.api.routes.browser_tools import browser_tools_router
from sovereign_backend.api.routes.research_tools import research_tools_router
from sovereign_backend.api.routes.productivity_tools import productivity_tools_router
from sovereign_backend.api.routes.extensions import extensions_router
from sovereign_backend.api.routes.mcp import mcp_router
from sovereign_backend.api.routes.plugins import plugins_router
from sovereign_backend.api.routes.session_memory import session_memory_router
from sovereign_backend.api.routes.long_term_memory import long_term_memory_router
from sovereign_backend.api.routes.project_memory import project_memory_router
from sovereign_backend.api.routes.knowledge_collections import knowledge_collections_router
from sovereign_backend.api.routes.knowledge_ingestion import knowledge_ingestion_router
from sovereign_backend.api.routes.retrieval import retrieval_router
from sovereign_backend.api.routes.retrieval_indexing import retrieval_indexing_router
from sovereign_backend.api.routes.rag import rag_router
from sovereign_backend.api.routes.general_assistant import general_assistant_router
from sovereign_backend.api.routes.coding_agent import coding_agent_router
from sovereign_backend.api.routes.writing_agent import writing_agent_router
from sovereign_backend.api.routes.business_agent import business_agent_router
from sovereign_backend.api.routes.research_agent import research_agent_router
from sovereign_backend.api.routes.marketing_agent import marketing_agent_router
from sovereign_backend.api.routes.planning import planning_router
from sovereign_backend.api.routes.agents import agents_router
from sovereign_backend.api.routes.skills import skills_router
from sovereign_backend.api.routes.model_selection import model_selection_router
from sovereign_backend.api.routes.authorization import authorization_router
from sovereign_backend.api.routes.execution import execution_router
from sovereign_backend.api.routes.observability import observability_router
from sovereign_backend.api.routes.tools import tools_router
from sovereign_backend.api.routes.workspace_tools import workspace_tools_router
from sovereign_backend.api.routes.terminal_tools import terminal_tools_router
from sovereign_backend.api.routes.evaluation import evaluation_router

__all__ = ["register_routers"]


def register_routers(app: FastAPI) -> None:
    app.include_router(liveness_router)
    app.include_router(readiness_router)
    app.include_router(metadata_router)
    app.include_router(tasks_router)
    app.include_router(jobs_router)
    app.include_router(job_events_router)
    app.include_router(health_details_router)
    app.include_router(profile_router)
    app.include_router(preferences_router)
    app.include_router(projects_router)
    app.include_router(workspaces_router)
    app.include_router(registry_models_router)
    app.include_router(registry_datasets_router)
    app.include_router(registry_artifacts_router)
    app.include_router(database_schema_router)
    app.include_router(backup_recovery_router)
    app.include_router(hardware_router)
    app.include_router(model_discovery_router)
    app.include_router(runtime_router)
    app.include_router(model_profiles_router)
    app.include_router(prompt_templates_router)
    app.include_router(generation_presets_router)
    app.include_router(generation_sessions_router)
    app.include_router(generation_streaming_router)
    app.include_router(benchmarking_router)
    app.include_router(providers_router)
    app.include_router(compatible_providers_router)
    app.include_router(provider_security_router)
    app.include_router(task_routing_router)
    app.include_router(planning_router)
    app.include_router(agents_router)
    app.include_router(skills_router)
    app.include_router(model_selection_router)
    app.include_router(authorization_router)
    app.include_router(execution_router)
    app.include_router(observability_router)
    app.include_router(tools_router)
    app.include_router(workspace_tools_router)
    app.include_router(terminal_tools_router)
    app.include_router(git_tools_router)
    app.include_router(browser_tools_router)
    app.include_router(research_tools_router)
    app.include_router(productivity_tools_router)
    app.include_router(extensions_router)
    app.include_router(mcp_router)
    app.include_router(plugins_router)
    app.include_router(session_memory_router)
    app.include_router(long_term_memory_router)
    app.include_router(project_memory_router)
    app.include_router(knowledge_collections_router)
    app.include_router(knowledge_ingestion_router)
    app.include_router(retrieval_router)
    app.include_router(retrieval_indexing_router)
    app.include_router(rag_router)
    app.include_router(general_assistant_router)
    app.include_router(coding_agent_router)
    app.include_router(writing_agent_router)
    app.include_router(business_agent_router)
    app.include_router(research_agent_router)
    app.include_router(marketing_agent_router)
    app.include_router(evaluation_router)
