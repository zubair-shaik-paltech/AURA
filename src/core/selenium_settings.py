from pydantic import BaseModel
from typing import List, Optional
import yaml
import os


# ------------------ BROWSER ------------------ #

class WindowSize(BaseModel):
    width: int = 1280
    height: int = 800


class BrowserConfig(BaseModel):
    name: str = "chrome"          # chrome | firefox | edge
    headless: bool = False
    incognito: bool = True
    window_size: WindowSize = WindowSize()


# ------------------ DRIVER ------------------ #

class DriverConfig(BaseModel):
    implicit_wait: int = 5
    page_load_timeout: int = 20
    script_timeout: int = 30


# ------------------ BROWSER OPTIONS ------------------ #

class ChromeOptionsConfig(BaseModel):
    disable_notifications: bool = True
    disable_infobars: bool = True
    start_maximized: bool = True
    args: List[str] = []


class FirefoxOptionsConfig(BaseModel):
    start_maximized: bool = True


class EdgeOptionsConfig(BaseModel):
    start_maximized: bool = True


# ------------------ EXECUTION ------------------ #

class SlowMotionConfig(BaseModel):
    enable: bool = False
    delay_ms: int = 300


class ExecutionConfig(BaseModel):
    screenshot_on_failure: bool = True
    screenshot_on_each_step: bool = False
    reset_output_folder: bool = True
    highlight_element: bool = True
    slow_motion: SlowMotionConfig = SlowMotionConfig()


# ------------------ WAIT STRATEGY ------------------ #

class FluentWaitConfig(BaseModel):
    timeout: int = 20
    polling_interval: int = 500


class WaitStrategyConfig(BaseModel):
    default_wait_type: str = "explicit"   # implicit | explicit | fluent
    fluent_wait: FluentWaitConfig = FluentWaitConfig()


# ------------------ GRID ------------------ #

class GridConfig(BaseModel):
    use_grid: bool = False
    grid_url: Optional[str] = "http://localhost:4444/wd/hub"


# ------------------ ROOT SETTINGS ------------------ #

class SeleniumSettings(BaseModel):
    browser: BrowserConfig = BrowserConfig()
    driver: DriverConfig = DriverConfig()

    chrome_options: ChromeOptionsConfig = ChromeOptionsConfig()
    firefox_options: FirefoxOptionsConfig = FirefoxOptionsConfig()
    edge_options: EdgeOptionsConfig = EdgeOptionsConfig()

    execution: ExecutionConfig = ExecutionConfig()
    wait_strategy: WaitStrategyConfig = WaitStrategyConfig()
    grid: GridConfig = GridConfig()


# ------------------ LOADER ------------------ #

def load_selenium_settings(
    yaml_path: str = "config/selenium_config.yaml"
) -> SeleniumSettings:
    if not os.path.exists(yaml_path):
        return SeleniumSettings()

    with open(yaml_path, "r") as f:
        data = yaml.safe_load(f) or {}

    return SeleniumSettings(**data)