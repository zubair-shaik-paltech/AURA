#       7.3

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class ConditionGenerator:

    def __init__(self):
        prompt = PromptReader()
        self.CONDITION_GENERATOR_PROMPT = prompt.read("condition generator")

    def process(self, condition: Dict, tools: Dict, elements: Dict, pages: List) -> Dict:

        prompt = self.CONDITION_GENERATOR_PROMPT.replace("{{conditions}}", str(condition)).replace("{{tools}}", str(tools)).replace("{{page_elements}}", str(elements)).replace("{{pages}}", str(pages))

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    import json
    from dotenv import load_dotenv
    from src.utils.helpers import filter_page_by_name
    load_dotenv()

    stage3 = ConditionGenerator()

    postconditions = [
         {
            "text" : "User is navigated to the products page https://www.saucedemo.com/inventory.html if login is successful",
            "tool_category" : "page_and_url_assertion",
            "page" : "PRODUCTS_PAGE"
         },
         {
            "text" : "Error message is displayed if login fails",
            "tool_category" : "element_existence",
            "page" : "LOGIN_PAGE"
         }
      ]

    tools = json.load(open("src/resources/tools.json"))

    pages = json.load(open("pages.json"))

    pages_data = [{'page_name': 'LOGIN_PAGE', 'page_description': 'Page for user login'}, {'page_name': 'PRODUCTS_PAGE', 'page_description': 'Page displaying available products'}, {'page_name': 'YOUR_CART_PAGE', 'page_description': 'Page displaying products in the cart'}]

    new_outcomes = []

    for condition in postconditions:
        tls = tools.get(condition.get("tool_category"), {}).copy()
        tls.update(tools.get(condition.get("validation_category", ""), {}))

        page = filter_page_by_name(pages, condition.get("page"))

        elements = page.get("elements")

        new_outcomes.append(stage3.process(condition, tls, elements, pages_data))

    print(new_outcomes)