from selenium.webdriver.chrome.webdriver import WebDriver

from src.core.tool_registry import ToolRegistry
from src.engine.page_loader import PageLoader
from src.core.testcontext import TestContext
from src.engine.action_execution import ActionExecutor
from src.utils.logger import framework_logger as log


class PageDetector:
    def __init__(self,
                driver: WebDriver,
                page_loader: PageLoader,
                action_executor: ActionExecutor):
        self.driver = driver
        self.page_loader = page_loader
        self.page_definition = None
        self.action_executor = action_executor
        self.testcontext = TestContext()
        ToolRegistry.register("APP_ACCESSIBLE", self._is_app_accessible)
        ToolRegistry.register("PAGE_IS", self._is_page)
        ToolRegistry.register("PAGE_IS_NOT", self._is_not_page)

    def detect_current_page(self):
        """
        Determines which page the user is currently on by evaluating page identity rules.
        Returns page_name if matched, else None.
        """
        all_pages = self.page_loader.get_all_pages()

        with log.block("DETECTING CURRENT PAGE"):
            for page_name, page_definition in all_pages.items():
                self.page_definition = page_definition
                log.info(f"Detecting page : {page_name}")
                if self._is_page_match(page_definition):
                    return page_name

        return None

    def _is_page_match(self, page_definition: dict) -> bool:
        """
        Checks if current browser page matches the given page definition.
        """
        identity_rules = page_definition.get("page_identity_rules", {})
        rules = identity_rules.get("all_must_be_true", [])

        for rule in rules:
            if not self._evaluate_rule(rule):
                return False

        return True

    def _evaluate_rule(self, condition: dict) -> bool:
        """
        Evaluates a single identity rule.
        """
        try:
            status = self.action_executor.execute_instruction(condition).get("status")
        except Exception as e:
            log.failure(f"Condition execution failed: {condition} | Error: {e}")
            return False

        return status == "PASS"
        
    
    def _is_app_accessible(self, condition) -> bool:
        try:
            page = self.detect_current_page()
            if page is None:
                raise Exception("app not accesible")
        except Exception as e:
            return e 

    def _is_page(self, condition: dict) -> bool:
        page_name = condition.get("value")
        current_page = self.detect_current_page()

        if current_page != page_name:
            raise Exception(f"Acual page: {current_page}, Expected page: {page_name}")
    
    def _is_not_page(self, condition: dict) -> bool:
        page_name = condition.get("value")
        return self._is_page(page_name)


if __name__ == "__main__":
    from src.tools.browser_manager import BrowserManager
    from .page_loader import PageLoader
    from src.tools.selenium_tools import SeleniumTools


    manager = BrowserManager()
    driver = manager.start_browser()
    tools = SeleniumTools(driver)

    loader = PageLoader("data/pages")
    loader.load_pages()

    detector = PageDetector(driver, loader)

    driver.get("https://uatweb.doctorcareanywhere.com")
    # tools.type_text("id=user-name", "standard_user")
    # tools.type_text("id=password", "secret_sauce")
    # tools.click("id=login-button")
    print("Detected Page:", detector.detect_current_page())

    manager.quit_browser()