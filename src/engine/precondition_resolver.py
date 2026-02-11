from src.engine.condition_evaluator import ConditionEvaluator
from src.engine.user_condition_evaluator import UserConditionEvaluator
from src.engine.workflow_loader import WorkflowLoader
from src.engine.workflow_matcher import WorkflowMatcher
from src.utils.logger import framework_logger as log

class PreconditionResolver:
    def __init__(self,
                generic_evaluator: ConditionEvaluator,
                user_evaluator: UserConditionEvaluator,
                workflow_matcher: WorkflowMatcher,
                workflow_loader: WorkflowLoader
            ):
        self.generic_evaluator = generic_evaluator
        self.user_evaluator = user_evaluator
        self.workflow_matcher = workflow_matcher
        self.workflow_loader = workflow_loader

    def ensure_preconditions(self, preconditions: list) -> dict:

        for condition in preconditions:
            log.info(f"Checking precondition: {condition}")

            if self.generic_evaluator.is_satisfied(condition):
                log.success(f"Satisfied by framework: {condition}")
                continue

            log.info("Trying user-defined preconditions")
            if self.user_evaluator.is_satisfied(condition):
                log.success(f"Satisfied by user rules: {condition}")
                continue

            if condition.get("on_fail") == "FAIL":
                log.failure(f"Mandatory precondition failed: {condition}")
                raise Exception(f"Unable to resolve precondition: {condition}")

            log.info(f"Precondition unresolved, needs resolution: {condition}")
            return condition

        return None

    def resolve_condition(self, condition: dict):
        condition_text = condition.get("type", "").replace("_", " ").lower()

        workflow_name = self.workflow_matcher.match_workflow(condition_text)
        if not workflow_name:
            log.failure(f"No workflow found to resolve condition: {condition}")
            raise Exception(f"No workflow found to resolve condition: {condition}")

        workflow_def = self.workflow_loader.get_workflow(workflow_name)

        log.info(
            f"Precondition '{condition.get('type')}' can be resolved using workflow: "
            f"{workflow_def.get('workflow_name')}"
        )

        return workflow_def