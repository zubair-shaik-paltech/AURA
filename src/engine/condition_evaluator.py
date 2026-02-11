from src.engine.page_detector import PageDetector
from src.engine.action_execution import ActionExecutor
from src.core.testcontext import TestContext
from src.utils.logger import framework_logger as log

class ConditionEvaluator:
    """
    Evaluates only framework-level generic preconditions.
    Supports ALL / ANY matching for list-based conditions.
    """

    def __init__(self,
                page_detector: PageDetector,
                action_executor: ActionExecutor):
        self.page_detector = page_detector
        self.action_executor = action_executor
        self.testcontext = TestContext()


    def is_satisfied(self, condition: dict) -> bool:
        try:
            status = self.action_executor.execute_instruction(condition).get("status")
            return status == "PASS"
        except Exception as e:
            log.failure(f"Framework condition execution failed: {condition} | Error: {e}")
            return False
