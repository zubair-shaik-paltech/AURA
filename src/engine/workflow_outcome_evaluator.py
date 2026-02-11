from src.core.testcontext import TestContext
from src.engine.condition_evaluator import ConditionEvaluator
from src.engine.user_condition_evaluator import UserConditionEvaluator
from src.utils.logger import framework_logger as log

class WorkflowOutcomeEvaluator:

    def __init__(self,
                generic_evaluator: ConditionEvaluator,
                user_evaluator: UserConditionEvaluator):
        self.generic_evaluator = generic_evaluator
        self.user_evaluator = user_evaluator
        self.testContext = TestContext()

    def evaluate(self, outcomes: list) -> dict:

        if not outcomes:
            log.info("No outcomes defined. Assuming PASS.")
            return

        expected_outcome = self.testContext.get("outcome")
        if not expected_outcome:
            log.info("No expected outcome provided. Skipping outcome validation.")
            return

        log.info("Evaluating workflow outcomes")

        for outcome in outcomes:
            conditions = outcome.get("conditions", [])
            case = outcome.get("case")

            if self._are_conditions_satisfied(conditions):
                log.info(f"Matched outcome case: {case}")

                if expected_outcome != case:
                    log.failure(
                        f"Outcome mismatch. Expected: {expected_outcome}, Actual: {case}"
                    )
                    raise Exception(
                        f"Expected outcome '{expected_outcome}', but got '{case}'"
                    )

                log.success(f"Outcome validated successfully: {case}")
                return

        log.failure("No outcome conditions matched. Workflow state is unknown.")
        raise Exception("No outcome conditions matched. Workflow state is unknown.")

    def _are_conditions_satisfied(self, conditions: list) -> bool:
        for condition in conditions:
            # Try framework evaluator
            if self.generic_evaluator.is_satisfied(condition):
                continue

            # Try user evaluator
            if self.user_evaluator.is_satisfied(condition):
                continue

            return False

        return True