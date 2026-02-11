#       7.1

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class TestCaseGenerator:

    def __init__(self):
        prompt = PromptReader()
        self.TEST_CASE_GENERATOR_PROMPT = prompt.read("test case generator")

    def process(self, requirements: str, outcomes: List, test_data: List) -> Dict:

        prompt = self.TEST_CASE_GENERATOR_PROMPT.replace("{{requirements}}", str(requirements)).replace("{{outcomes}}", str(outcomes)).replace("{{test_data}}", str(test_data))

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

    stage3 = TestCaseGenerator()
