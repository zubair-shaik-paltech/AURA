import os
import yaml
from selenium import webdriver
from selenium.webdriver.edge.options import Options as EdgeOptions
from selenium.webdriver.edge.service import Service as EdgeService
from selenium.webdriver.chrome.options import Options as ChromeOptions
from selenium.webdriver.chrome.service import Service as ChromeService
from selenium.webdriver.firefox.options import Options as FirefoxOptions
from selenium.webdriver.firefox.service import Service as FirefoxService


class BrowserManager:
    def __init__(self, config_path: str = "config/selenium_config.yaml"):
        self.config_path = config_path
        self.driver = None
        self.config = self._load_config()

    def _load_config(self):
        if not os.path.exists(self.config_path):
            raise FileNotFoundError(f"Selenium config file not found at {self.config_path}")

        with open(self.config_path, "r") as file:
            return yaml.safe_load(file)

    def start_browser(self):
        browser_name = self.config["browser"]["name"].lower()
        use_grid = self.config.get("grid", {}).get("use_grid", False)

        if use_grid:
            self.driver = self._start_remote_browser()
        else:
            if browser_name == "chrome":
                self.driver = self._start_chrome()
            elif browser_name == "firefox":
                self.driver = self._start_firefox()
            elif browser_name == "edge":
                self.driver = self._start_edge()
            else:
                raise ValueError(f"Unsupported browser: {browser_name}")

        self._apply_timeouts()
        return self.driver

    def _start_chrome(self):
        chrome_options = ChromeOptions()

        browser_cfg = self.config["browser"]
        chrome_cfg = self.config.get("chrome_options", {})

        if browser_cfg.get("headless", False):
            chrome_options.add_argument("--headless=new")

        if browser_cfg.get("incognito", False):
            chrome_options.add_argument("--incognito")

        if chrome_cfg.get("disable_notifications", False):
            chrome_options.add_argument("--disable-notifications")

        if chrome_cfg.get("disable_infobars", False):
            chrome_options.add_argument("--disable-infobars")

        args = chrome_cfg.get("args", [])
        for arg in args:
            chrome_options.add_argument(arg)

        window_size = browser_cfg.get("window_size", {})
        if window_size:
            chrome_options.add_argument(f"--window-size={window_size['width']},{window_size['height']}")

        service = ChromeService()
        driver = webdriver.Chrome(service=service, options=chrome_options)

        if chrome_cfg.get("start_maximized", False):
            driver.maximize_window()

        return driver

    def _start_firefox(self):
        firefox_options = FirefoxOptions()
        browser_cfg = self.config["browser"]
        firefox_cfg = self.config.get("firefox_options", {})

        if browser_cfg.get("headless", False):
            firefox_options.add_argument("--headless")

        service = FirefoxService()
        driver = webdriver.Firefox(service=service, options=firefox_options)

        if firefox_cfg.get("start_maximized", False):
            driver.maximize_window()

        return driver

    def _start_edge(self):
        edge_options = EdgeOptions()
        browser_cfg = self.config["browser"]
        edge_cfg = self.config.get("edge_options", {})

        if browser_cfg.get("headless", False):
            edge_options.add_argument("--headless")

        service = EdgeService()
        driver = webdriver.Edge(service=service, options=edge_options)

        if edge_cfg.get("start_maximized", False):
            driver.maximize_window()

        return driver

    def _start_remote_browser(self):
        grid_cfg = self.config.get("grid", {})
        grid_url = grid_cfg.get("grid_url")

        if not grid_url:
            raise ValueError("Grid URL is required when use_grid is true")

        browser_name = self.config["browser"]["name"].lower()

        capabilities = {
            "browserName": browser_name
        }

        driver = webdriver.Remote(
            command_executor=grid_url,
            desired_capabilities=capabilities
        )

        return driver

    def _apply_timeouts(self):
        driver_cfg = self.config.get("driver", {})

        implicit_wait = driver_cfg.get("implicit_wait", 0)
        page_load_timeout = driver_cfg.get("page_load_timeout", 30)
        script_timeout = driver_cfg.get("script_timeout", 30)

        if implicit_wait:
            self.driver.implicitly_wait(implicit_wait)

        self.driver.set_page_load_timeout(page_load_timeout)
        self.driver.set_script_timeout(script_timeout)

    def quit_browser(self):
        if self.driver:
            self.driver.quit()
            self.driver = None


# For manual testing
if __name__ == "__main__":
    manager = BrowserManager()
    driver = manager.start_browser()
    driver.get("https://www.saucedemo.com/")
    input("Press Enter to close browser...")
    manager.quit_browser()
