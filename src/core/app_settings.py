from pydantic import BaseModel
import yaml
import os
from typing import Optional


class PathsConfig(BaseModel):
    requirements_dir: str = "data/requirements"
    pages_dir: str = "data/pages"
    workflows_dir: str = "data/workflows"
    preconditions_dir: str = "data/preconditions"
    vector_stores_dir: str = "data/vector_stores"
    test_cases_dir: str = "data/test_cases"
    outputs_dir: str = "output/"
    reports_dir: str = "output/reports"
    logs_dir: str = "output/logs"
    screenshots_dir: str = "output/screenshots"


class ExecutionConfig(BaseModel):
    testcontext: str = "per_test"
    browser_mode: str = "per_test"
    run_mode: str = "sequential"
    stop_on_failure: bool = True
    max_retry_per_step: int = 1
    retry_on_failure: bool = True


class AppConfig(BaseModel):
    name: str = "Autonomous AI Test Platform"
    environment: str = "local"


class TestSelection(BaseModel):
    mode: str = "by_file"
    files: list = []
    tags: list = []
    ids: list = []


class RootAppSettings(BaseModel):
    app: AppConfig = AppConfig()
    paths: PathsConfig = PathsConfig()
    execution: ExecutionConfig = ExecutionConfig()
    test_selection: TestSelection = TestSelection()


def load_app_settings(yaml_path: str = "config/app_config.yaml") -> RootAppSettings:
    """
    Loads app settings.
    Uses defaults if YAML not found.
    Overrides defaults if YAML is present.
    """
    if not os.path.exists(yaml_path):
        # No YAML → return defaults
        return RootAppSettings()

    with open(yaml_path, "r") as f:
        data = yaml.safe_load(f) or {}

    return RootAppSettings(**data)
