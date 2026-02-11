#       3

from typing import Dict, List
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class WorkflowParser:

    def __init__(self):
        prompt = PromptReader()
        self.WORKFLOW_PARSER_PROMPT = prompt.read("workflow parser")

    def process(self, raw_text: str, existing_workflows: List) -> Dict:

        prompt = self.WORKFLOW_PARSER_PROMPT.replace("{{requirements}}", raw_text).replace("{{existing_workflows}}", str(existing_workflows))

        response = LLMClient.generate(
            prompt=prompt
        )

        classified = extract_json(response)

        return classified


if __name__=="__main__":
    from dotenv import load_dotenv
    load_dotenv()

    stage0 = WorkflowParser()

    with open("data/requirements/login.txt", "r") as f:
        text = f.read()
        print(stage0.process(text, []))