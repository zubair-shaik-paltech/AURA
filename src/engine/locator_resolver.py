import re
from selenium.webdriver.common.by import By

from src.engine.page_loader import PageLoader
from src.core.element_registry import ElementRegistry
from src.core.testcontext import TestContext

class LocatorResolver:
    """
    Resolves element names to actual locators using page definitions.
    Uses cache for performance.
    """

    # ToDo: Integrate the LocatorResolver code here to get locators in Runtime

    def __init__(self,
                page_loader: PageLoader):
        self.page_loader = page_loader
        self.testcontext = TestContext()
        self.cache = {}

    def resolve(self, element_name: str, current_page: str) -> str:
        """
        Main entry point.
        Returns locator string for given element name.
        """
        cache_key = f"{current_page}::{element_name}"
        if cache_key in self.cache:
            print(f"⚡ Locator cache hit: {cache_key}")
            return self.cache[cache_key]

        page_def = self.page_loader.get_page(current_page)

        if not page_def:
            raise Exception(f"No page definition found for page: {current_page}")

        elements = page_def.get("elements", {})

        if element_name not in elements:
            raise Exception(f"Element '{element_name}' not found in page '{current_page}' definition")

        locator = elements[element_name].get("locator")

        if not locator:
            raise Exception(f"Locator not defined for element '{element_name}' on page '{current_page}'")

        # Cache it
        self.cache[cache_key] = locator

        return locator
    
    def parse_locator(self, locator: str) -> tuple:
        """
        Convert string locator to (By, value) tuple.
        """

        locator = ElementRegistry.get_first(locator)
        locator = self.resolve_locator(locator)

        if locator.startswith("//") or locator.startswith("(//"):
            return (By.XPATH, locator)

        if locator.startswith("css="):
            return (By.CSS_SELECTOR, locator.replace("css=", ""))

        if locator.startswith("id="):
            return (By.ID, locator.replace("id=", ""))

        if locator.startswith("name="):
            return (By.NAME, locator.replace("name=", ""))

        if locator.startswith("class="):
            return (By.CLASS_NAME, locator.replace("class=", ""))

        raise Exception(f"Unsupported locator format: {locator}")
    
    def resolve_locator(self, raw_locator: str):
        placeholders = self.testcontext.get("locator_placeholder", {})
        resolved = raw_locator

        for key in re.findall(r"\{\{(.*?)\}\}", raw_locator):
            if key not in placeholders:
                raise Exception(f"Missing locator_placeholder for '{key}'")

            value = placeholders[key]

            # value refers to testcontext
            if isinstance(value, str) and value.startswith("<") and value.endswith(">"):
                ctx_key = value[1:-1]
                value = self.testcontext.get(ctx_key)

                if value is None:
                    raise Exception(f"Missing testcontext value '{ctx_key}'")

            resolved = resolved.replace(f"{{{{{key}}}}}", str(value))

        # Final safety check
        if "{{" in resolved or "}}" in resolved:
            raise Exception(f"Unresolved placeholders in locator: {resolved}")

        return resolved
