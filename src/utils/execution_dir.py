import os
from datetime import datetime
from src.core.app_settings import load_app_settings

settings = load_app_settings()

def create_execution_dir():
    ts = datetime.now().strftime("%Y%m%d_%H%M%S")
    base_dir = os.path.abspath(os.path.join(settings.paths.outputs_dir, f"execution_artifacts/run_{ts}"))
    os.makedirs(base_dir, exist_ok=True)
    os.makedirs(os.path.join(base_dir, "logs"), exist_ok=True)
    os.makedirs(os.path.join(base_dir, "screenshots"), exist_ok=True)
    return base_dir