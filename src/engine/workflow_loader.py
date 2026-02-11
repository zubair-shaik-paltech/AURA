import os
import json
from pathlib import Path


class WorkflowLoader:
    def __init__(self, workflows_dir: str):
        self.workflows_dir = Path(workflows_dir)
        self.workflows = {}

    def load_workflows(self):
        """
        Loads all workflow JSON files into memory.
        """
        if not os.path.exists(self.workflows_dir):
            raise FileNotFoundError(f"Workflows directory not found: {self.workflows_dir}")

        for file_name in os.listdir(self.workflows_dir):
            if file_name.endswith(".json"):
                file_path = os.path.join(self.workflows_dir, file_name)
                with open(file_path, "r", encoding="utf-8") as file:
                    workflow_data = json.load(file)
                    workflow_name = workflow_data.get("workflow_name")

                    if not workflow_name:
                        raise ValueError(f"'workflow_name' missing in {file_name}")

                    self.workflows[workflow_name] = workflow_data

        return self.workflows

    def get_workflow(self, workflow_name: str):
        """
        Returns workflow definition by name.
        """
        return self.workflows.get(workflow_name)

    def get_all_workflows(self):
        """
        Returns all loaded workflows.
        """
        return self.workflows


if __name__ == "__main__":
    workflow = WorkflowLoader("data/workflows")
    workflow.load_workflows()
    # print(workflow.get_all_workflows())
    print(workflow.get_workflow("USER_LOGIN"))