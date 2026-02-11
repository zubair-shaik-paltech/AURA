from typing import List, Dict

from src.engine import locator_resolver
from src.core.testcontext import TestContext
from src.engine.page_detector import PageDetector
from src.tools.selenium_tools import SeleniumTools
from src.engine.workflow_loader import WorkflowLoader
from src.engine.action_execution import ActionExecutor
from src.engine.workflow_matcher import WorkflowMatcher
from src.engine.condition_evaluator import ConditionEvaluator
from src.engine.precondition_resolver import PreconditionResolver
from src.engine.user_condition_evaluator import UserConditionEvaluator
from src.engine.workflow_outcome_evaluator import WorkflowOutcomeEvaluator

from src.utils.logger import framework_logger as log


class OrchestratorAgent:
    def __init__(
        self,
        page_detector: PageDetector,
        workflow_loader: WorkflowLoader,
        workflow_matcher: WorkflowMatcher,
        action_executor: ActionExecutor,
        generic_evaluator: ConditionEvaluator,
        user_conditions_evaluator: UserConditionEvaluator,
        precondition_resolver: PreconditionResolver,
        outcome_evaluator: WorkflowOutcomeEvaluator
    ):
        self.page_detector = page_detector
        self.workflow_loader = workflow_loader
        self.workflow_matcher = workflow_matcher
        self.action_executor = action_executor
        self.generic_condition_evaluator = generic_evaluator
        self.user_conditions_evaluator = user_conditions_evaluator
        self.precondition_resolver = precondition_resolver
        self.postcondition_resolver = outcome_evaluator
        self.testcontext = TestContext()

    # ---------------- PUBLIC ENTRY ---------------- #

    def run_test_case(self, test_title: str, test_steps: List[str], test_data: Dict[str, str], outcome: str):
        """
        Main entry point to execute a test case.
        """
        with log.block(f"TEXT TITLE: {test_title}"):

            # Load test data into test context
            with log.block("TEST CONTEXT INITIALIZATION"):
                for key, value in test_data.items():
                    self.testcontext.set(key, value)
                    log.info(f"Context set: {key} = {value}")

                self.testcontext.set("outcome", outcome)
                log.info(f"Expected outcome set: {outcome if outcome else "None"}")

            try:
                # Execute each test step
                for step in test_steps:
                    with log.block(f"TEST STEP: {step}"):
                        self._process_step(step)

                log.success("TEST CASE PASSED")
                
            except Exception as e:
                log.failure("TEST CASE ERROR")


    # ---------------- CORE LOGIC ---------------- #

    def _process_step(self, step: str):
        """
        Process a single test step.
        """
        with log.block(f"PROCESSING STEP"):
        
            # 1. Detect current page
            current_page = self.page_detector.detect_current_page()
            log.info(f"Current page detected: {current_page}")

            # 2. Match workflow for this step
            workflow_name = self.workflow_matcher.match_workflow(step)
            if not workflow_name:
                log.failure(f"No workflow matched for step: {step}")
                raise Exception(f"No workflow matched for step: {step}")

            log.info(f"Matched workflow: {workflow_name}")

            # 3. Load workflow definition
            workflow_def = self.workflow_loader.get_workflow(workflow_name)
            if not workflow_def:
                log.failure(f"Workflow definition not found: {workflow_name}")
                raise Exception(f"Workflow definition not found: {workflow_name}")

            # 4. Check and satisfy preconditions
            with log.block("PRECONDITIONS"):
                self._handle_preconditions(workflow_def)

            # 5. Execute workflow
            with log.block("WORKFLOW EXECUTION"):
                self._execute_workflow(workflow_def)

            # 6. Check and satisfy post conditions
            with log.block("POSTCONDITIONS"):
                self._handle_postconditions(workflow_def)

            log.success("STEP COMPLETED")

    # ---------------- PRECONDITIONS ---------------- #

    def _handle_preconditions(self, workflow_def: dict):
        if not workflow_def:
            return

        pre_conditions = workflow_def.get("pre_conditions", [])

        if not pre_conditions:
            log.info("No preconditions to satisfy.")
            return

        with log.block("PRECONDITIONS RESOLUTION"):
            while True:
                condition = self.precondition_resolver.ensure_preconditions(pre_conditions)

                if not condition:
                    log.success(
                        f"All preconditions satisfied for workflow: "
                        f"{workflow_def.get('workflow_name')}"
                    )
                    return

                log.info(f"Precondition not satisfied: {condition}")

                resolver_workflow = self.precondition_resolver.resolve_condition(condition)

                if resolver_workflow == workflow_def:
                    log.failure(
                        f"Circular precondition resolution detected for "
                        f"{workflow_def.get('workflow_name')}"
                    )
                    raise Exception(
                        f"Circular precondition resolution detected for "
                        f"{workflow_def.get('workflow_name')}"
                    )

                with log.block(
                    f"RESOLVING VIA WORKFLOW: {resolver_workflow.get('workflow_name')}"
                ):
                    # Recursively satisfy resolver workflow preconditions
                    self._handle_preconditions(resolver_workflow)

                    # Execute resolver workflow (still under same test step)
                    self._execute_workflow(resolver_workflow)

    # ---------------- POSTCONDITIONS ---------------- #

    def _handle_postconditions(self, workflow_def: dict):
        post_conditions = workflow_def.get("outcomes", [])

        if not post_conditions:
            log.info("No postconditions to validate.")
            return

        with log.block("POSTCONDITIONS VALIDATION"):
            self.postcondition_resolver.evaluate(post_conditions)
            log.success("Postconditions validated")

    # ---------------- WORKFLOW EXECUTION ---------------- #

    def _execute_workflow(self, workflow_def: dict):
        """
        Executes steps defined in workflow.
        """
        steps = workflow_def.get("steps", [])

        with log.block(
            f"WORKFLOW: {workflow_def.get('workflow_name')} "
            f"({len(steps)} steps)"
        ):
            for step in steps:
                res = self.action_executor.execute_instruction(step)

                if res.get("status") == "RESOLVE":
                    wf_name = res.get("workflow_name")
                    if not wf_name:
                        log.failure("Workflow name not defined in RESOLVE action")
                        raise Exception("Workflow name not defined")

                    wf = self.workflow_loader.get_workflow(wf_name)
                    if not wf:
                        log.failure(f"Resolver workflow not found: {wf_name}")
                        raise Exception(f"Workflow not found: {wf_name}")

                    with log.block(f"NESTED WORKFLOW CALL: {wf.get('workflow_name')}"):
                        self._handle_preconditions(wf)
                        self._execute_workflow(wf)
                        self._handle_postconditions(wf)

                elif res.get("status") == "FAIL":
                    log.failure(f"Step failed: {res.get('error')}")
                    raise Exception(f"Step failed: {res.get('error')}")

            log.success(f"Workflow completed: {workflow_def.get('workflow_name')}")

            

if __name__ == "__main__":
    from src.tools.browser_manager import BrowserManager
    from src.tools.selenium_tools import SeleniumTools
    from src.engine.page_loader import PageLoader
    from src.engine.page_detector import PageDetector
    from src.engine.workflow_loader import WorkflowLoader
    from src.engine.workflow_matcher import WorkflowMatcher
    from engine.action_execution import ActionExecutor
    from src.engine.locator_resolver import LocatorResolver

    from src.llms.embedding_client import EmbeddingClient


    # # Setup browser
    manager = BrowserManager()
    driver = manager.start_browser()
    tools = SeleniumTools(driver)

    # # Load pages
    page_loader = PageLoader("data/pages")
    page_loader.load_pages()

    # # Setup detectors
    page_detector = PageDetector(driver, page_loader)

    # # Load workflows
    workflow_loader = WorkflowLoader("data/workflows")
    workflow_loader.load_workflows()

    # # Setup matcher
    embedding_client = EmbeddingClient()
    workflow_matcher = WorkflowMatcher(workflow_loader, embedding_client)

    locator_resolver = LocatorResolver(page_loader, page_detector)
    action_execution = ActionExecutor(tools, locator_resolver)

    # Create orchestrator
    orchestrator = OrchestratorAgent(
        page_detector=page_detector,
        workflow_matcher=workflow_matcher,
        workflow_loader=workflow_loader,
        selenium_tools=tools,
        action_executor=action_execution,
        locator_resolver=locator_resolver,
        rule_file_path="data//users_preconditions.json"
    )

    # Run test case
    # orchestrator.run_test_case([
    #         "Login to application"
    #     ],
    #     {
    #         "username": "standard_user",
    #         "password": "secret_sauce"
    #     },
    #     outcome="VALID_LOGIN"
    # )
    orchestrator.run_test_case([
            "Login to application with invalid creds"
        ],
        {
            "username": "dkd",
            "password": "secret_sauce"
        },
        outcome="INVALID_LOGIN"
    )

    manager.quit_browser()
