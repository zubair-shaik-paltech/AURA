import os
from pathlib import Path

from src.core.app_settings import load_app_settings

from src.agents.page_generator import PageGenerator
from src.utils.file_handlers import read_text_file, write_json_file

app_settings = load_app_settings()

page_generator = PageGenerator()

requirement_paths = app_settings.paths.requirements_dir

for file in os.listdir(requirement_paths):
    file_path = Path(requirement_paths) / file

    requirements = read_text_file(file_path)
    
    pages = page_generator.create_pages(requirements)

    pages_path = app_settings.paths.pages_dir
    for page in pages:
        page_file_path = Path(pages_path) / page['page_name'].lower() + ".json"
        write_json_file(page_file_path)