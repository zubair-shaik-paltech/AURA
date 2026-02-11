from pathlib import Path
from dotenv import load_dotenv
load_dotenv()

from src.agents.page_generator import PageGenerator
from src.llms.workflow_parser import WorkflowParser
from src.llms.action_breaker import ActionBreaker
from src.llms.page_assigner import PageAssigner
from src.llms.category_assigner import CategoryAssigner
from src.llms.outcome_formater import OutcomeFormatter
from src.llms.action_generator import ActionGenerator
from src.llms.outcomes_generator import OutcomeGenerator
from src.llms.condition_generator import ConditionGenerator

from src.utils.helpers import get_pages_data, merge_workflows, get_workflows_data, filter_page_by_name
from src.utils.file_handlers import read_json_file

class WorkflowGenerator:

    def __init__(self):

        self.page_generator = PageGenerator()
        self.workflow_parser = WorkflowParser()
        self.action_breaker = ActionBreaker()
        self.page_assigner = PageAssigner()
        self.category_assigner = CategoryAssigner()
        self.action_generator = ActionGenerator()
        self.outcome_formater = OutcomeFormatter()
        self.outcome_generator = OutcomeGenerator()
        self.condition_generator = ConditionGenerator()

        self.existing_workflows = {} # ToDo
        self.tools = read_json_file(Path("src/resources/tools.json"))


    def create_workflows(self, requirements, pages = None):
        
        if pages is None:
            pages = self.page_generator.create_pages(requirements)

        raw_workflows = self.workflow_parser.process(requirements, self.existing_workflows)
        print("################1!!!!!!!!!!!!!!!!!!")
        print(raw_workflows)

        detailed_workflows = []
        for raw_workflow in raw_workflows:
            detailed_workflows.append(self.action_breaker.process(raw_workflow))

        for detailed_workflow in detailed_workflows:
            detailed_workflow['outcomes'] = self.outcome_formater.process(detailed_workflow.get("outcomes", []), requirements).get("outcomes")
        print("################2!!!!!!!!!!!!!!!!!!")
        print(detailed_workflows)

        pages_assigned = []
        pages_data = get_pages_data(pages)

        category_assigned = []
        categories = self.tools.get("categories")

        for detailed_workflow in detailed_workflows:
            pages_assigned.append(self.page_assigner.process(detailed_workflow, pages_data))
            category_assigned.append(self.category_assigner.process(detailed_workflow, categories))

        merged_workflows = merge_workflows(pages_assigned, category_assigned)
        print("################3!!!!!!!!!!!!!!!!!!")
        print(merged_workflows)

        workflow_data = get_workflows_data(detailed_workflows).extend(self.existing_workflows)

        for merged_workflow in merged_workflows:

            new_steps = []

            for step in merged_workflow.get("steps", []):

                tls = self.tools.get(step.get("tool_category"), {}).copy()
                tls.update(self.tools.get(step.get("validation_category", ""), {}))

                page = filter_page_by_name(pages, step.get("page"))

                elements = page.get("elements")

                new_steps.append(self.action_generator.process(step, tls, workflow_data, elements))

            merged_workflow['steps'] = new_steps

            new_outcomes = []

            for outcome in merged_workflow.get("outcomes", []):

                tls = self.tools.get(outcome.get("tool_category"), {}).copy()
                tls.update(self.tools.get(outcome.get("validation_category", ""), {}))

                page = filter_page_by_name(pages, outcome.get("page"))

                elements = page.get("elements")

                new_outcomes.append(self.outcome_generator.process(outcome, tls, elements)['outcome'])
            
            merged_workflow['outcomes'] = new_outcomes

            new_preconditions = []

            for condition in merged_workflow.get("preconditions"):

                tls = self.tools.get(condition.get("tool_category"), {}).copy()
                tls.update(self.tools.get(condition.get("validation_category", ""), {}))

                page = filter_page_by_name(pages, condition.get("page"))

                elements = page.get("elements")

                new_preconditions.append(self.condition_generator.process(condition, tls, elements, pages_data).get("conditions"))

            merged_workflow['preconditions'] = new_preconditions

            new_postconditions = []

            for condition in merged_workflow.get("postconditions"):

                tls = self.tools.get(condition.get("tool_category"), {}).copy()
                tls.update(self.tools.get(condition.get("validation_category", ""), {}))

                page = filter_page_by_name(pages, condition.get("page"))

                elements = page.get("elements")

                new_postconditions.append(self.condition_generator.process(condition, tls, elements, pages_data).get("conditions"))

            merged_workflow['postconditions'] = new_postconditions

            print(merged_workflow)


        print("################4!!!!!!!!!!!!!!!!!!")
        print(merged_workflows)

        for workflow in merged_workflows:
            test_data = []
            for step in workflow['steps']:
                for value in step.get("value", ""):
                    value = str(value)
                    if value.startswith("<") and value.endswith(">"):
                        test_data.append(value)
            for condition in workflow['preconditions']:
                for value in condition.get("value", ""):
                    value = str(value)
                    if value.startswith("<") and value.endswith(">"):
                        test_data.append(value)
            for condition in workflow['postconditions']:
                for value in condition.get("value", ""):
                    value = str(value)
                    if value.startswith("<") and value.endswith(">"):
                        test_data.append(value)
            for outcome in workflow.get('outcomes', []):
                for condition in outcome.get("conditions", []):
                    for value in condition.get("value", []):
                        value = str(value)
                        if value.startswith("<") and value.endswith(">"):
                            test_data.append(value)
            
            workflow['test_data_requirements'] = test_data

