import os
import json
from pathlib import Path

class PageLoader:
    def __init__(self, pages_dir: str):
        self.pages_dir = Path(pages_dir)
        self.pages = {}

    def load_pages(self):
        """
        Loads all page definition JSON files from pages directory into memory.
        """
        if not os.path.exists(self.pages_dir):
            raise FileNotFoundError(f"Pages directory not found: {self.pages_dir}")

        for file_name in os.listdir(self.pages_dir):
            if file_name.endswith(".json"):
                file_path = os.path.join(self.pages_dir, file_name)
                with open(file_path, "r", encoding="utf-8") as file:
                    page_data = json.load(file)
                    page_name = page_data.get("page_name")
                    if not page_name:
                        raise ValueError(f"'page_name' missing in {file_name}")
                    self.pages[page_name] = page_data

        return self.pages

    def get_page(self, page_name: str):
        """
        Returns page definition by name.
        """
        return self.pages.get(page_name)

    def get_all_pages(self):
        """
        Returns all loaded page definitions.
        """
        return self.pages

if __name__ == "__main__":
    # page = PageLoader("\\data\\pages")
    from src.core.app_settings import load_app_settings

    settings = load_app_settings()

    page = PageLoader(settings.paths.pages_dir)
    page.load_pages()
    # print(page.get_all_pages())
    print(page.get_page("LOGIN_PAGE"))