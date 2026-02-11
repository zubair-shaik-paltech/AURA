#       7.1

from typing import Dict
from src.llms.llm_client import LLMClient
from src.utils.json_utils import extract_json
from src.utils.prompt_reader import PromptReader


class ActionGenerator:

    def __init__(self):
        prompt = PromptReader()
        self.ACTION_GENERATOR_PROMPT = prompt.read("action generator")

    def process(self, step: Dict, tools: Dict, workflows: Dict, elements: Dict) -> Dict:

        prompt = self.ACTION_GENERATOR_PROMPT.replace("{{step}}", str(step)).replace("{{tools}}", str(tools)).replace("{{workflows}}", str(workflows)).replace("{{elements}}", str(elements))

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

    stage3 = ActionGenerator()

    steps = [
      {
         "text":"Enter a valid username in the username field",
         "tool_category":"form_and_input",
         "page":"LOGIN_PAGE"
      },
      {
         "text":"Enter a valid password in the password field",
         "tool_category":"form_and_input",
         "page":"LOGIN_PAGE"
      },
      {
         "text":"Press the login button",
         "tool_category":"interaction",
         "page":"LOGIN_PAGE"
      },
      {
         "text":"If the username is empty, an error message 'Username is required' is displayed",
         "tool_category":"element_text_assertion",
         "validation_category":"element_text_assertion",
         "page":"LOGIN_PAGE"
      },
      {
         "text":"If the password is empty, an error message 'Password is required' is displayed",
         "tool_category":"element_text_assertion",
         "validation_category":"element_text_assertion",
         "page":"LOGIN_PAGE"
      },
      {
         "text":"If the credentials are invalid, an error message 'Username and password do not match any user in this service' is displayed",
         "tool_category":"element_text_assertion",
         "validation_category":"element_text_assertion",
         "page":"LOGIN_PAGE"
      }
   ]

    tools = json.load(open("tools.json"))
    workflows = json.load(open("workflows.json"))

    ret_workflows = []

    for workflow in workflows:
        ret_workflows.append({
            "workflow_name": workflow.get("workflow_name", ""),
            "workflow_descriptoin": workflow.get("workflow_description", "")
        })

    pages = json.load(open("pages.json"))

    new_steps = []

    for step in steps:
        tls = tools.get(step.get("tool_category"), {}).copy()
        tls.update(tools.get(step.get("validation_category", ""), {}))

        page = filter_page_by_name(pages, step.get("page"))

        elements = page.get("elements")

        new_steps.append(stage3.process(step, tools, workflows, elements))

    print(new_steps)