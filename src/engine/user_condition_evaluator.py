from src.engine.action_execution import ActionExecutor
from src.engine.condition_evaluator import ConditionEvaluator
from src.utils.logger import framework_logger as log

class UserConditionEvaluator:
    """
    Evaluates application-specific preconditions using user-defined rule sets.
    Supports ALL / ANY matching.
    """

    def __init__(self,
                rule_file_path: str,
                generic_evaluator: ConditionEvaluator,
                action_executor: ActionExecutor):
        self.generic_evaluator = generic_evaluator
        self.action_executor = action_executor
        self.rules = self._load_rules(rule_file_path)

    def _load_rules(self, path: str) -> dict:
        # ToDO: add to handle multiple json files
        import json
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def is_satisfied(self, condition: dict) -> bool:
        try:
            status = self.action_executor.execute_instruction(condition).get("status")
            if status == "PASS":
                return True
        except Exception:
            pass

        condition_type = condition.get("type")
        rule_set = self.rules.get(condition_type)

        log.info(f"Evaluating user-defined rules for condition: {condition_type}")

        # If ANY rule is satisfied → condition satisfied
        if rule_set:
            for rule in rule_set:
                if self.generic_evaluator.is_satisfied(rule):
                    log.success(f"User rule satisfied: {rule}")
                    return True

        log.failure(f"No user-defined rules satisfied for condition: {condition_type}")
        return False