from typing import List
from copy import deepcopy 
from src.core.testcontext import TestContext

def evaluate_multiple_values(condition: dict, evaluator_func) -> bool:
    if not condition.get("value"):
        return evaluator_func(condition)
    
    values = condition.get("value")
    match = condition.get("match")
    param = condition.copy()

    results = []
    for value in values:
        param['value'] = value
        results.append(evaluator_func(param))

    if match == "ANY":
        return any(results)

    # Default = ALL
    return all(results)


def resolve_values(values: list, testcontext: TestContext) -> list:
    for i in range(len(values)):
        value = values[i]
        if value:
            value = value.replace("<", "").replace(">", "")
            value = testcontext.get(value, value)
            values[i] = value
    return values

def resolve_instruciton(instruction: dict, testcontext: TestContext) -> dict:

    if not instruction.get("action"):
        instruction['action'] = instruction['type']

    values = instruction.get("value", [])
    matcher = instruction.get("match")

    if isinstance(values, str):
            values = [values]
        
    if not matcher:
        matcher = "ALL"
    instruction['matcher'] = matcher
        
    instruction['value'] = resolve_values(values, testcontext)

    return instruction


def merge_dicts(dict1, dict2):
    """
    Merge two workflow dictionaries.
    - Merge list sections on 'text'
    - Preserve all fields from both dicts
    """

    def merge_items(list1, list2):
        merged = {}

        for item in list1 + list2:
            text = item.get("text")
            if text not in merged:
                merged[text] = deepcopy(item)
            else:
                # merge fields if same text exists in both
                merged[text].update(item)

        return list(merged.values())

    merged_workflow = {}

    # Top-level simple fields (assumed identical or last one wins)
    for key in dict1.keys() | dict2.keys():
        if key in ["preconditions", "steps", "outcomes", "postconditions"]:
            merged_workflow[key] = merge_items(
                dict1.get(key, []),
                dict2.get(key, [])
            )
        else:
            merged_workflow[key] = dict2.get(key, dict1.get(key))

    return merged_workflow

def merge_workflows(workflows1, workflows2):

    workflows = []

    for workflow1, workflow2 in zip(workflows1, workflows2):
        workflows.append(merge_dicts(workflow1, workflow2))

    return workflows

def filter_page_by_name(pages: dict, page_name: str):
    for page in pages:
        if page.get("page_name", "") == page_name:
            return page

def get_pages_data(pages: List):
    pages_data = []

    for page in pages:
        pages_data.append({
            page['page_name'],
            page['page_description']
        })

    return pages_data

def get_workflows_data(workflows: dict):
    workflows_data = []

    for workflow in workflows:
        workflows_data.append({
            workflow['workflow_name'],
            workflow['workflow_description']
        })

    return workflows_data