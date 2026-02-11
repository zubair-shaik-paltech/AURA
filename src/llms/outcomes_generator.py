#       7.2

from typing import Dict
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class OutcomeGenerator:

    def __init__(self):
        prompt = PromptReader()
        self.OUTCOMES_GENERATOR_PROMPT = prompt.read("outcomes generator")

    def process(self, outcome: Dict, tools: Dict, elements: Dict) -> Dict:

        prompt = self.OUTCOMES_GENERATOR_PROMPT.replace("{{outcomes}}", str(outcome)).replace("{{tools}}", str(tools)).replace("{{page_elements}}", str(elements))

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

    stage3 = OutcomeGenerator()

    outcomes = [
        {
            'text': 'login_is_successful:user is on products page',
            'page': 'PRODUCTS_PAGE',
            'tool_category': 'page_and_url_assertion'
        },
        {
            'text': "login_fails_due_to_empty_username:error message 'Username is required' is displayed on login page",
            'page': 'LOGIN_PAGE',
            'tool_category': 'element_text_assertion',
            'validation_category': 'element_text_assertion'
        },
        {
            'text': "login_fails_due_to_empty_password:error message 'Password is required' is displayed on login page",
            'page': 'LOGIN_PAGE',
            'tool_category': 'element_text_assertion',
            'validation_category': 'element_text_assertion'
        },
        {
            'text': "login_fails_due_to_invalid_credentials:error message 'Username and password do not match any user in this service' is displayed on login page",
            'page': 'LOGIN_PAGE',
            'tool_category': 'element_text_assertion',
            'validation_category': 'element_text_assertion'
        }
    ]

    tools = json.load(open("src/resources/tools.json"))

    pages = json.load(open("pages.json"))

    new_outcomes = []

    for outcome in outcomes:
        tls = tools.get(outcome.get("tool_category"), {}).copy()
        tls.update(tools.get(outcome.get("validation_category", ""), {}))

        page = filter_page_by_name(pages, outcome.get("page"))

        elements = page.get("elements")
        print(stage3.process(outcome, tls, elements))
        break

        # new_outcomes.append(stage3.process(outcome, tls, elements))

    print(new_outcomes)