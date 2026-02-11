from src.core.testcontext import TestContext
from src.core.tool_registry import ToolRegistry
from src.core.selenium_settings import load_selenium_settings
from src.utils.screenshot_manager import ScreenshotManager
from src.utils.helpers import evaluate_multiple_values, resolve_instruciton
from src.utils.logger import framework_logger as log
from src.utils.logger import FrameworkLogger

class ActionExecutor:
    """
    Responsible for executing low-level instructions using SeleniumTools.
    No intelligence. No decision making. Just execution.
    """

    def __init__(self):
        self.testcontext = TestContext()
        self.screenshots: ScreenshotManager = None
        self.logger: FrameworkLogger = None 
        self.config = load_selenium_settings()       
        
    def execute_instruction(self, condition: dict) -> dict:
        """
        Execute a single instruction.
        instruction example:
        {
            "action": "CLICK",
            "target": "...",
            "value": "..."
        }
        """

        self.testcontext.set(
            "locator_placeholder",
            condition.get("locator_placeholder", {})
        )

        execute_if = condition.get("execute_if")
        if execute_if:
            action = execute_if.get("type")
            validator = ToolRegistry.get(action)
            if not validator:
                raise Exception(f"Can't validate step conditon : {action}")
            try:
                inst = resolve_instruciton(execute_if.copy(), self.testcontext)
                evaluate_multiple_values(inst, validator)
            except Exception:
                log.info("execute_if condition not satisfied. Skipping step.")

                if self.screenshots and self.config.execution.screenshot_on_each_step:
                    self.screenshots.capture("_skipped")

                return self._skip()

        kind = condition.get("kind")

        if kind == "WORKFLOW_CALL":
            return self._resolve(
                condition.get("workflow_name"),
                condition.get("inputs")
            )

        elif kind == "REMEMBER":
            store_as = condition.get("store_as")
            if not store_as:
                raise Exception("store_as key is not defined.")

            value_from = condition.get("value_from")
            if value_from:
                attribute = "text"
                target = value_from
                if "::" in value_from:
                    attribute = value_from.split("::")[0]
                    target = value_from.split("::")[1]

                inst = condition.copy()
                inst["target"] = target
                inst["value"] = attribute

                try:
                    result = ""
                    if attribute == "text":
                        text_getter = ToolRegistry.get("GET_TEXT")
                        result = text_getter(inst)
                    else:
                        attribute_getter = ToolRegistry.get("GET_VALUE")
                        result = attribute_getter(inst)

                    self.testcontext.set(store_as, result)
                    log.success(f"Remembered value '{result}' as '{store_as}'")

                    if self.screenshots and self.config.execution.screenshot_on_each_step:
                        self.screenshots.capture()

                    return self._pass("stored value", "REMEMBER")

                except Exception as e:
                    log.failure(
                        f"Failed to remember value for target '{target}', "
                        f"attribute '{attribute}' as '{store_as}'"
                    )

                    if self.screenshots and self.config.execution.screenshot_on_failure:
                        self.screenshots.capture("_remember_fail")

                    return self._fail("remember", e, "REMEMBER")

            else:
                value = condition.get("value")
                if not value:
                    raise Exception(f"Nothing to remember for {store_as}")

                self.testcontext.set(store_as, value)
                log.success(f"Remembered value '{value}' as '{store_as}'")

                if self.screenshots and self.config.execution.screenshot_on_each_step:
                    self.screenshots.capture()

                return self._pass("stored value", "REMEMBER")

        instruction = resolve_instruciton(condition.copy(), self.testcontext)
        expected_page = instruction.get("expected_page")

        action = instruction.get("action")
        executor = ToolRegistry.get(action)
        if not executor:
            raise Exception(f"Cannot perform action: {action}")

        retry_cfg = instruction.get("retry")
        max_attempts = retry_cfg.get("max_attempts", 1) if retry_cfg else 1

        attempt = 1

        while attempt <= max_attempts:
            try:
                evaluate_multiple_values(instruction, executor)
                log.success(
                    f"Task executed: {action}, "
                    f"target={instruction.get('target')}, "
                    f"value={instruction.get('value')}"
                )
                if self.screenshots and self.config.execution.screenshot_on_each_step:
                    self.screenshots.capture()

                if expected_page:
                    try:
                        page_validator = ToolRegistry.get("PAGE_IS")
                        page_validator({"value": expected_page})
                        log.success(f"Validated page: {expected_page}")

                        if self.screenshots and self.config.execution.screenshot_on_each_step:
                            self.screenshots.capture()
                        
                        return self._pass(action, kind)
                    
                    except Exception as e:
                        return self._fail(action, e, kind)

                return self._pass(action, kind)

            except Exception as execution_error:
                log.failure(
                    f"Task failed: {action}, "
                    f"target={instruction.get('target')}, "
                    f"value={instruction.get('value')}"
                )

                if self.screenshots and self.config.execution.screenshot_on_failure:
                    self.screenshots.capture("_fail")

                # No retry configured -> fail immediately
                if not retry_cfg:
                    return self._fail(action, execution_error, kind)

                # Last attempt exhausted -> fail
                if attempt == max_attempts:
                    return self._fail(action, execution_error, kind)

                # Evaluate retry condition
                retry_condition = retry_cfg.get("on_failure_condition")
                if not retry_condition:
                    return self._fail(action, execution_error, kind)

                retry_condition = retry_condition.copy()
                retry_condition = resolve_instruciton(
                    retry_condition, self.testcontext
                )

                condition_type = (
                    retry_condition.get("action")
                    or retry_condition.get("type")
                )

                validator = ToolRegistry.get(condition_type)
                if not validator:
                    raise Exception(
                        f"No validator for retry condition: {condition_type}"
                    )

                try:
                    evaluate_multiple_values(retry_condition, validator)
                    log.info(
                        f"Retrying action '{action}' "
                        f"based on condition '{condition_type}'"
                    )
                except Exception:
                    return self._fail(action, execution_error, kind)

                attempt += 1

        return self._fail(action, "Failed", kind)

    def _pass(self, action, kind):
        return {
            "status": "PASS",
            "action": action,
            "kind": kind
        }

    def _fail(self, action, error, kind):
        return {
            "status": "FAIL",
            "action": action,
            "error": error,
            "kind": kind
        }

    def _resolve(self, workflow, inputs):
        return {
            "status": "RESOLVE",
            "workflow_name": workflow,
            "inputs": inputs
        }
    
    def _skip(self):
        return {
            "status": "SKIP",
        }
    
if __name__ == "__main__":

    from src.engine.workflow_loader import WorkflowLoader

    from src.core.app_settings import load_app_settings

    app_settings = load_app_settings()

    workflow_loader = WorkflowLoader(app_settings.paths.workflows_dir)
    workflow_loader.load_workflows()
    a = workflow_loader.get_workflow("USER_LOGIN")['steps'][1]

    ea = ActionExecutor()
    ea.execute_instruction(a)

    print(a)