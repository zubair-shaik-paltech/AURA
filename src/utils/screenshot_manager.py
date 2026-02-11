import os
from selenium.webdriver.chrome.webdriver import WebDriver
from src.core.app_settings import RootAppSettings
from src.utils.execution_context import ExecutionContext

class ScreenshotManager:
    def __init__(self,
            driver: WebDriver,
            base_dir: str,
            context: ExecutionContext,
            config: RootAppSettings):
        self.driver = driver
        self.context = context
        self.config = config
        self.ss_dir = os.path.join(base_dir, "screenshots")
        os.makedirs(self.ss_dir, exist_ok=True)

    def capture(self, suffix=""):
        node = self.context.current_node()
        if not node:
            return None

        event_id = self.context.next_event_id()
        filename = f"eid_{event_id:06d}{suffix}.png"

        path = os.path.join(self.ss_dir, filename)
        self.driver.save_screenshot(path)

        return path