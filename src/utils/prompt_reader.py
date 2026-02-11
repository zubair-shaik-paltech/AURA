from pathlib import Path

from src.core.base_settings import settings

PROMPT_PATHS = {
    "system prompt" : Path("system_prompt.txt"),
    "requirement parser" : Path("requirement_parser.txt"),
    "element generator" : Path("element_generator.txt"),
    "validation generator" : Path("validation_generator.txt"),
    "workflow parser": Path("workflow_parser.txt"),
    "action breaker": Path("action_breaker.txt"),
    "outcome formatter" : Path("outcome_formater.txt"),
    "page assigner": Path("page_assigner.txt"),
    "category assigner": Path("category_assigner.txt"),
    "action generator": Path("action_generator.txt"),
    "outcomes generator": Path("outcomes_generator.txt"),
    "condition generator": Path("condition_generator.txt"),
    "test case generator": Path("test_case_generator.txt")
}

class PromptReader:
    def __init__(self):
        self.prompts = {}

    def read(self, type : str) -> str:
        if type not in self.prompts.keys():
            path = settings.prompts_path / PROMPT_PATHS[type.lower().strip()]
            with open(path, "r") as f:
                self.prompts[type] = f.read()
        
        return self.prompts.get(type, "")
    
if __name__ == "__main__":
    promptReader = PromptReader()
    print(promptReader.read("resume reader"))