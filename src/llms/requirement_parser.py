#      1

from typing import Dict
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class RequirementParser:

    def __init__(self):
        prompt = PromptReader()
        self.REQUIREMENT_PARSER_PROMPT = prompt.read("requirement parser")

    def process(self, raw_text: str) -> Dict:

        prompt = self.REQUIREMENT_PARSER_PROMPT.replace("{{requirements}}", raw_text)

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()

    stage0 = RequirementParser()

    with open("data/requirements/login.txt", "r") as f:
        text = f.read()
        print(stage0.process(text))
        