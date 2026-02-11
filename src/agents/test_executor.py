import os
import shutil

from src.core.testcontext import TestContext
from src.engine.page_loader import PageLoader
from src.engine.page_detector import PageDetector
from src.tools.selenium_tools import SeleniumTools
from src.tools.browser_manager import BrowserManager
from src.llms.embedding_client import EmbeddingClient
from src.engine.workflow_loader import WorkflowLoader
from src.engine.action_execution import ActionExecutor
from src.engine.workflow_matcher import WorkflowMatcher
from src.engine.locator_resolver import LocatorResolver
from src.agents.orchestrator_agent import OrchestratorAgent
from src.engine.condition_evaluator import ConditionEvaluator
from src.engine.precondition_resolver import PreconditionResolver
from src.engine.user_condition_evaluator import UserConditionEvaluator
from src.engine.workflow_outcome_evaluator import WorkflowOutcomeEvaluator

from src.core.app_settings import load_app_settings
from src.core.bootstrap import bootstrap_frameworks
from src.core.selenium_settings import load_selenium_settings
from src.utils.logger import framework_logger as log

from src.utils.execution_dir import create_execution_dir
from src.utils.execution_context import ExecutionContext
from src.utils.logger import FrameworkLogger
from src.utils.screenshot_manager import ScreenshotManager

_APP_CONTEXT = {
    "initialized": False,
    "manager": None,
    "driver": None,
    "page_loader": None,
    "workflow_loader": None,
    "embedding_client": None,
    "workflow_matcher": None,
    "registries_bootstrapped": False,
    "browser_initialized": False
}


def setup_framework(browser_mode="per_test"):
    app_settings = load_app_settings()
    selenium_settings = load_selenium_settings()

    # ---------- LOAD ONCE ----------
    if not _APP_CONTEXT["initialized"]:
        
        if os.path.isdir(selenium_settings.execution.reset_output_folder) and selenium_settings.execution.reset_output_folder:
            shutil.rmtree(app_settings.paths.outputs_dir)

        page_loader = PageLoader(app_settings.paths.pages_dir)
        page_loader.load_pages()

        workflow_loader = WorkflowLoader(app_settings.paths.workflows_dir)
        workflow_loader.load_workflows()

        embedding_client = EmbeddingClient()

        workflow_matcher = WorkflowMatcher(
            workflow_loader,
            embedding_client,
            index_path=app_settings.paths.vector_stores_dir + "/workflows.index",
            meta_path=app_settings.paths.vector_stores_dir + "/workflows_meta.json"
        )

        _APP_CONTEXT["page_loader"] = page_loader
        _APP_CONTEXT["workflow_loader"] = workflow_loader
        _APP_CONTEXT["embedding_client"] = embedding_client
        _APP_CONTEXT["workflow_matcher"] = workflow_matcher
        _APP_CONTEXT["initialized"] = True

    # ---------- BROWSER ----------
    browser_recreated = False

    if browser_mode == "per_test" or _APP_CONTEXT["driver"] is None:
        manager = BrowserManager()
        driver = manager.start_browser()
        _APP_CONTEXT["manager"] = manager
        _APP_CONTEXT["driver"] = driver
        browser_recreated = True

    driver = _APP_CONTEXT["driver"]

    if browser_recreated or not _APP_CONTEXT.get("selenium_tools"):
        locator_resolver = LocatorResolver(_APP_CONTEXT["page_loader"])
        selenium_tools = SeleniumTools(driver, locator_resolver)

        _APP_CONTEXT["locator_resolver"] = locator_resolver
        _APP_CONTEXT["selenium_tools"] = selenium_tools
    else:
        locator_resolver = _APP_CONTEXT["locator_resolver"]
        selenium_tools = _APP_CONTEXT["selenium_tools"]

    if browser_recreated or not _APP_CONTEXT["registries_bootstrapped"]:
        from src.core.tool_registry import ToolRegistry
        from src.core.element_registry import ElementRegistry

        ToolRegistry.clear()
        ElementRegistry.clear()

        bootstrap_frameworks(
            selenium_tools,
            _APP_CONTEXT["page_loader"],
            locator_resolver
        )
        _APP_CONTEXT["registries_bootstrapped"] = True

    action_executor = ActionExecutor()
    page_detector = PageDetector(driver, _APP_CONTEXT["page_loader"], action_executor)
    condition_evaluator = ConditionEvaluator(page_detector, action_executor)
    user_condition_evaluator = UserConditionEvaluator(
        app_settings.paths.preconditions_dir,
        condition_evaluator,
        action_executor
    )
    workflow_outcome_evaluator = WorkflowOutcomeEvaluator(
        condition_evaluator,
        user_condition_evaluator
    )

    precondition_resolver = PreconditionResolver(
        generic_evaluator=condition_evaluator,
        user_evaluator=user_condition_evaluator,
        workflow_matcher=_APP_CONTEXT["workflow_matcher"],
        workflow_loader=_APP_CONTEXT["workflow_loader"]
    )

    agent = OrchestratorAgent(
        page_detector=page_detector,
        workflow_loader=_APP_CONTEXT["workflow_loader"],
        workflow_matcher=_APP_CONTEXT["workflow_matcher"],
        action_executor=action_executor,
        generic_evaluator=condition_evaluator,
        user_conditions_evaluator=user_condition_evaluator,
        precondition_resolver=precondition_resolver,
        outcome_evaluator=workflow_outcome_evaluator
    )

    return agent


def test_executor(
    test_id: str,
    test_title: str,
    test_steps: list,
    test_data: dict = {},
    outcome: str = "",
    browser_mode: str = "per_test",
    testcontext: str = "per_test"
):
    
    # -------- EXISTING BEHAVIOR --------
    agent = setup_framework(
        browser_mode=browser_mode
    )

    # -------- PER TEST CONTEXT --------
    if testcontext == "per_test":
        agent.testcontext = TestContext()

    # -------- NEW: EXECUTION RUNTIME (SAFE ADDITION) --------
    base_dir = create_execution_dir()
    execution_context = ExecutionContext()

    logger = log.attach_execution(
        base_dir=base_dir,
        context=execution_context
    )

    screenshot_manager = ScreenshotManager(
        driver=_APP_CONTEXT["driver"],
        base_dir=base_dir,
        context=execution_context,
        config=load_app_settings()
    )

    # Attach runtime to action executor (NO LOGIC CHANGE)
    agent.action_executor.testcontext = agent.testcontext
    agent.action_executor.logger = logger
    agent.action_executor.screenshots = screenshot_manager


    # -------- EXISTING EXECUTION --------
    agent.run_test_case(
        test_title=test_title,
        test_steps=test_steps,
        test_data=test_data,
        outcome=outcome
    )

    # -------- EXISTING CLEANUP --------
    if browser_mode == "per_test":
        _APP_CONTEXT["manager"].quit_browser()
        _APP_CONTEXT["driver"] = None
        _APP_CONTEXT["manager"] = None
