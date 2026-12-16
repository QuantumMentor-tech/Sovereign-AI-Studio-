"""
FastAPI application lifespan manager — Step 25 (updated).
Startup order: config → state → database → task registry → job system → event broker → ready.
"""
from __future__ import annotations
import logging
from contextlib import asynccontextmanager
from typing import AsyncIterator, TYPE_CHECKING
from fastapi import FastAPI

if TYPE_CHECKING:
    from sovereign_backend.config import BackendSettings

logger = logging.getLogger(__name__)
__all__ = ["make_lifespan"]


def make_lifespan(settings: "BackendSettings"):
    @asynccontextmanager
    async def lifespan(app: FastAPI) -> AsyncIterator[None]:
        from sovereign_backend.state import ServiceState
        from sovereign_backend.tasks.catalog import build_production_registry
        from sovereign_backend.jobs.manager import JobManager
        from sovereign_backend.jobs.worker_pool import WorkerPool
        from sovereign_backend.events.broker import EventBroker

        state: ServiceState = app.state.service_state

        logger.info(
            '{"event": "service_starting", "service": "sovereign-backend", "backend_version": "%s"}',
            state.backend_version,
        )

        if settings.host != "127.0.0.1":
            state.mark_failed()
            raise RuntimeError(f"Startup refused: host must be 127.0.0.1, got {settings.host!r}")

        try:
            raw = settings.auth_token.get_secret_value()
            if not raw or len(raw) < 32:
                raise ValueError("Token too short")
        except Exception:
            state.mark_failed()
            raise RuntimeError("Startup refused: authentication token is not properly configured")

        from sovereign_backend.observability.redaction import register_active_token
        register_active_token(settings.auth_token.get_secret_value())

        # ── Database initialization ──────────────────────────────────────────
        db_manager = None
        if settings.data_dir:
            from pathlib import Path
            from sovereign_backend.database.config import DatabaseConfig
            from sovereign_backend.database.manager import DatabaseManager
            try:
                db_config = DatabaseConfig(
                    data_dir=Path(settings.data_dir).resolve(),
                    auto_apply_migrations=settings.auto_apply_migrations,
                    busy_timeout_ms=settings.sqlite_busy_timeout_ms,
                )
                db_manager = DatabaseManager(db_config)
                await db_manager.initialize()
                logger.info('{"event": "database_initialized", "schema_version": %d}', db_manager.schema_version)
            except ValueError as exc:
                state.mark_failed()
                logger.error('{"event": "database_init_failed", "error_code": "%s"}', str(exc))
                raise RuntimeError(f"Startup refused: database initialization failed: {exc}") from exc
        else:
            logger.info('{"event": "database_skipped", "reason": "data_dir_not_configured"}')

        app.state.db_manager = db_manager

        # ── Profile and preferences services ────────────────────────────────
        profile_service = None
        preferences_service = None
        project_service = None
        workspace_service = None
        if db_manager is not None and db_manager.status == "ready":
            from sovereign_backend.profile.service import ProfileService
            from sovereign_backend.preferences.service import PreferencesService
            from sovereign_backend.projects.service import ProjectService
            from sovereign_backend.workspaces.service import WorkspaceService
            profile_service = ProfileService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            preferences_service = PreferencesService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            project_service = ProjectService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            workspace_service = WorkspaceService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            logger.info('{"event": "domain_services_initialized"}')
        app.state.profile_service = profile_service
        app.state.preferences_service = preferences_service
        app.state.project_service = project_service
        app.state.workspace_service = workspace_service

        # ── Registry services ─────────────────────────────────────────────
        model_service = None
        dataset_service = None
        artifact_service = None
        if db_manager is not None and db_manager.status == "ready":
            from sovereign_backend.registry.models.service import ModelService
            from sovereign_backend.registry.datasets.service import DatasetService
            from sovereign_backend.registry.artifacts.service import ArtifactService
            model_service = ModelService(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)
            dataset_service = DatasetService(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)
            artifact_service = ArtifactService(db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms)
            logger.info('{"event": "registry_services_initialized"}')
        app.state.model_service = model_service
        app.state.dataset_service = dataset_service
        app.state.artifact_service = artifact_service

        # ── Prompt, preset, and session services (Step 35) ───────────────
        prompt_template_service = None
        generation_preset_service = None
        generation_session_service = None
        if db_manager is not None and db_manager.status == "ready":
            from sovereign_backend.prompts.service import PromptTemplateService
            from sovereign_backend.generation_presets.service import GenerationPresetService
            from sovereign_backend.sessions.service import GenerationSessionService
            prompt_template_service = PromptTemplateService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            generation_preset_service = GenerationPresetService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
            generation_session_service = GenerationSessionService(
                db_config.db_path, busy_timeout_ms=db_config.busy_timeout_ms
            )
        app.state.prompt_template_service = prompt_template_service
        app.state.generation_preset_service = generation_preset_service
        app.state.generation_session_service = generation_session_service

        # ── Runtime coordinator ───────────────────────────────────────────
        from sovereign_backend.runtime.coordinator import RuntimeCoordinator
        runtime_db_path = db_config.db_path if db_manager is not None else None
        runtime_coordinator = RuntimeCoordinator(
            db_path=runtime_db_path,
            busy_timeout_ms=db_config.busy_timeout_ms if db_manager is not None else 5000,
        )
        app.state.runtime_coordinator = runtime_coordinator
        logger.info('{"event": "runtime_coordinator_initialized"}')

        streaming_coord = None
        if db_manager is not None and db_manager.status == "ready":
            from sovereign_backend.generation_streaming.coordinator import StreamingGenerationCoordinator
            streaming_coord = StreamingGenerationCoordinator(
                db_path=db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
                runtime_coordinator=runtime_coordinator,
            )
        app.state.streaming_generation_coordinator = streaming_coord

        provider_gateway = None
        compatible_service = None
        provider_security_svc = None
        task_routing_svc = None
        planning_svc = None
        agent_registry_svc = None
        model_selection_svc = None
        authorization_svc = None
        if db_manager is not None and db_manager.status == "ready":
            from sovereign_backend.providers.gateway import ProviderGatewayService
            from sovereign_backend.providers.compatible.service import CompatibleProviderService
            from sovereign_backend.provider_security import ProviderSecurityService
            from sovereign_backend.orchestration import TaskRoutingService
            from sovereign_backend.planning import PlanningService
            from sovereign_backend.agents import AgentRegistryService
            from sovereign_backend.selection import ModelSelectionService
            from sovereign_backend.authorization import AuthorizationService
            provider_gateway = ProviderGatewayService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
            )
            compatible_service = CompatibleProviderService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
            )
            provider_security_svc = ProviderSecurityService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
            )
            task_routing_svc = TaskRoutingService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
                provider_security=provider_security_svc,
            )
            planning_svc = PlanningService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
                provider_security=provider_security_svc,
            )
            agent_registry_svc = AgentRegistryService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
            )
            model_selection_svc = ModelSelectionService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
                provider_security=provider_security_svc,
                agent_registry=agent_registry_svc,
            )
            authorization_svc = AuthorizationService(
                db_config.db_path,
                busy_timeout_ms=db_config.busy_timeout_ms,
                provider_security=provider_security_svc,
                agent_registry=agent_registry_svc,
            )
            from sovereign_backend.execution import ExecutionCoordinator, ExecutionRepository
            execution_repo = ExecutionRepository(db_config.db_path)
            execution_coord = ExecutionCoordinator(
                repo=execution_repo,
                planning_repo=planning_svc._repo,
                selection_repo=model_selection_svc._repo,
                agent_registry=agent_registry_svc,
                auth_service=authorization_svc,
                provider_security=provider_security_svc,
            )
            execution_coord.recover_orphaned_runs_on_startup()
            from sovereign_backend.observability import ObservabilityService
            observability_svc = ObservabilityService(db_config.db_path)
            from sovereign_backend.tools import (
                BuiltInPythonToolExecutor,
                ToolInvocationCoordinator,
                ToolRegistry,
                ToolRepository,
            )
            tool_repo = ToolRepository(db_config.db_path)
            tool_registry = ToolRegistry(tool_repo)
            tool_registry.initialize()
            tool_executor = BuiltInPythonToolExecutor(registry=tool_registry)
            tool_coordinator = ToolInvocationCoordinator(
                registry=tool_registry,
                executor=tool_executor,
                auth_service=authorization_svc,
            )
            execution_coord.tool_coordinator = tool_coordinator
            from sovereign_backend.workspace_tools import WorkspaceToolsService
            workspace_tools_svc = WorkspaceToolsService(
                db_config.db_path,
                sovereign_data_dir=db_config.data_dir,
            )
            from sovereign_backend.terminal_tools import TerminalToolsService
            terminal_tools_svc = TerminalToolsService(
                db_config.db_path,
                workspace_tools_service=workspace_tools_svc,
            )
            terminal_tools_svc.recover_on_startup()
            from sovereign_backend.git_tools import GitToolsService
            git_tools_svc = GitToolsService(
                db_config.db_path,
                workspace_tools_service=workspace_tools_svc,
            )
            git_tools_svc.recover_on_startup()
            from sovereign_backend.browser_tools import BrowserSessionService
            browser_session_svc = BrowserSessionService(db_config.db_path)
            browser_session_svc.recover_on_startup()
            from sovereign_backend.research_tools import ResearchToolsService
            research_tools_svc = ResearchToolsService(db_config.db_path)
            from sovereign_backend.productivity_tools import ProductivityToolsService
            productivity_tools_svc = ProductivityToolsService(
                db_config.db_path,
                workspace_tools_service=workspace_tools_svc,
            )
            from sovereign_backend.extensions import ExtensionsService
            extensions_svc = ExtensionsService(db_config.db_path)
            extensions_svc.recover_on_startup()
            from sovereign_backend.memory import SessionMemoryService
            session_memory_svc = SessionMemoryService(db_config.db_path)
            from sovereign_backend.memory.long_term import LongTermMemoryService
            long_term_memory_svc = LongTermMemoryService(db_config.db_path)
            from sovereign_backend.memory.project import ProjectMemoryService
            project_memory_svc = ProjectMemoryService(db_config.db_path)
            from sovereign_backend.knowledge import KnowledgeService
            knowledge_svc = KnowledgeService(db_config.db_path)
            knowledge_svc.recover_on_startup()
            from sovereign_backend.retrieval import RetrievalService
            retrieval_svc = RetrievalService(db_config.db_path)
            retrieval_svc.recover_on_startup()
            from sovereign_backend.rag import RagService
            rag_svc = RagService(db_config.db_path)
            rag_svc.recover_on_startup()
            from sovereign_backend.agents.general_assistant import GeneralAssistantService
            general_assistant_svc = GeneralAssistantService(db_config.db_path)
            general_assistant_svc.recover_on_startup()
            from sovereign_backend.agents.coding_agent import CodingAgentService
            coding_agent_svc = CodingAgentService(db_config.db_path)
            coding_agent_svc.recover_on_startup()
            from sovereign_backend.agents.writing_agent import WritingAgentService
            writing_agent_svc = WritingAgentService(db_config.db_path)
            writing_agent_svc.recover_on_startup()
            from sovereign_backend.agents.business_agent import BusinessAgentService
            business_agent_svc = BusinessAgentService(db_config.db_path)
            business_agent_svc.recover_on_startup()
            from sovereign_backend.agents.research_agent import ResearchAgentService
            research_agent_svc = ResearchAgentService(db_config.db_path)
            research_agent_svc.recover_on_startup()
            from sovereign_backend.agents.marketing_agent import MarketingAgentService
            marketing_agent_svc = MarketingAgentService(db_config.db_path)
            marketing_agent_svc.recover_on_startup()
            from sovereign_backend.evaluation import EvaluationService
            evaluation_svc = EvaluationService(db_config.db_path)
            evaluation_svc.recover_on_startup()
            evaluation_svc.ensure_default_suite()
        app.state.provider_gateway_service = provider_gateway
        app.state.compatible_provider_service = compatible_service
        app.state.provider_security_service = provider_security_svc
        app.state.task_routing_service = task_routing_svc
        app.state.planning_service = planning_svc
        app.state.agent_registry_service = agent_registry_svc
        app.state.model_selection_service = model_selection_svc
        app.state.authorization_service = authorization_svc
        app.state.execution_coordinator = execution_coord if db_manager is not None else None
        app.state.observability_service = observability_svc if db_manager is not None else None
        app.state.tool_registry = tool_registry if db_manager is not None else None
        app.state.tool_invocation_coordinator = tool_coordinator if db_manager is not None else None
        app.state.workspace_tools_service = workspace_tools_svc if db_manager is not None else None
        app.state.terminal_tools_service = terminal_tools_svc if db_manager is not None else None
        app.state.git_tools_service = git_tools_svc if db_manager is not None else None
        app.state.browser_session_service = browser_session_svc if db_manager is not None else None
        app.state.research_tools_service = research_tools_svc if db_manager is not None else None
        app.state.productivity_tools_service = productivity_tools_svc if db_manager is not None else None
        app.state.extensions_service = extensions_svc if db_manager is not None else None
        app.state.session_memory_service = session_memory_svc if db_manager is not None else None
        app.state.long_term_memory_service = long_term_memory_svc if db_manager is not None else None
        app.state.project_memory_service = project_memory_svc if db_manager is not None else None
        app.state.knowledge_service = knowledge_svc if db_manager is not None else None
        app.state.retrieval_service = retrieval_svc if db_manager is not None else None
        app.state.rag_service = rag_svc if db_manager is not None else None
        app.state.general_assistant_service = general_assistant_svc if db_manager is not None else None
        app.state.coding_agent_service = coding_agent_svc if db_manager is not None else None
        app.state.writing_agent_service = writing_agent_svc if db_manager is not None else None
        app.state.business_agent_service = business_agent_svc if db_manager is not None else None
        app.state.research_agent_service = research_agent_svc if db_manager is not None else None
        app.state.marketing_agent_service = marketing_agent_svc if db_manager is not None else None
        app.state.evaluation_service = evaluation_svc if db_manager is not None else None

        event_broker = EventBroker()
        app.state.event_broker = event_broker
        registry = build_production_registry()
        job_manager = JobManager(
            registry,
            broker=event_broker,
            runtime_coordinator=runtime_coordinator,
        )
        worker_pool = WorkerPool(job_manager)
        app.state.job_manager = job_manager
        app.state.worker_pool = worker_pool
        await worker_pool.start()
        await event_broker.start_heartbeat()

        # ── Hardware service (non-blocking — started after readiness) ───────
        from sovereign_backend.hardware.service import HardwareService
        from sovereign_backend.hardware.cache import HardwareCache
        data_dir_path = None
        if settings.data_dir:
            from pathlib import Path
            data_dir_path = Path(settings.data_dir).resolve()
        hw_cache = HardwareCache()
        hw_service = HardwareService(data_dir=data_dir_path, cache=hw_cache)
        app.state.hardware_service = hw_service
        logger.info('{"event": "hardware_service_initialized"}')

        logger.info('{"event": "service_lifespan_ready", "service": "sovereign-backend"}')
        yield

        # ── Shutdown ─────────────────────────────────────────────────────────
        state.mark_stopping()
        logger.info('{"event": "service_stopping", "service": "sovereign-backend"}')
        await event_broker.stop()
        app.state.event_broker = None
        job_manager.begin_shutdown()
        await job_manager.drain_queued_jobs()
        await worker_pool.stop()
        app.state.job_manager = None
        app.state.worker_pool = None
        app.state.db_manager = None
        app.state.project_service = None
        app.state.workspace_service = None
        app.state.model_service = None
        app.state.dataset_service = None
        app.state.artifact_service = None
        # Clear hardware cache on shutdown — never persisted
        provider_gw = getattr(app.state, "provider_gateway_service", None)
        if provider_gw is not None:
            provider_gw.shutdown()
            app.state.provider_gateway_service = None
        compat_svc = getattr(app.state, "compatible_provider_service", None)
        if compat_svc is not None:
            compat_svc.credentials.clear_all()
            app.state.compatible_provider_service = None
        prov_sec_svc = getattr(app.state, "provider_security_service", None)
        if prov_sec_svc is not None:
            prov_sec_svc.shutdown()
            app.state.provider_security_service = None
        app.state.task_routing_service = None
        app.state.planning_service = None
        app.state.agent_registry_service = None
        app.state.model_selection_service = None
        app.state.authorization_service = None
        app.state.execution_coordinator = None
        app.state.observability_service = None
        app.state.tool_registry = None
        app.state.tool_invocation_coordinator = None
        app.state.workspace_tools_service = None
        app.state.terminal_tools_service = None
        app.state.git_tools_service = None
        hw_svc = getattr(app.state, "hardware_service", None)
        if hw_svc is not None:
            hw_svc.clear_cache()
        app.state.hardware_service = None
        # Shutdown streaming generation coordinator
        stream_coord = getattr(app.state, "streaming_generation_coordinator", None)
        if stream_coord is not None:
            await stream_coord.shutdown()
        app.state.streaming_generation_coordinator = None
        # Shutdown runtime coordinator
        rt_coord = getattr(app.state, "runtime_coordinator", None)
        if rt_coord is not None:
            rt_coord.shutdown()
        app.state.runtime_coordinator = None
        state.mark_stopped()
        logger.info('{"event": "service_stopped", "service": "sovereign-backend"}')
        from sovereign_backend.observability.redaction import clear_active_tokens
        clear_active_tokens()

    return lifespan
