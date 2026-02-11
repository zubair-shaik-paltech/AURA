import os
import json

from src.agents.test_executor import test_executor
from src.core.app_settings import load_app_settings

app_settings = load_app_settings()

test_path = app_settings.paths.test_cases_dir

# ---------------- LOAD ALL TEST FILES ---------------- #

all_tests = {}

for file_name in os.listdir(test_path):
    if not file_name.endswith(".json"):
        continue

    file_path = os.path.join(test_path, file_name)
    with open(file_path, "r", encoding="utf-8") as f:
        tests = json.load(f)
        all_tests.update(tests)

# ---------------- FILTER TESTS ---------------- #

selected_tests = {}

mode = app_settings.test_selection.mode

if mode == "by_file":
    allowed_files = {
        f if f.endswith(".json") else f + ".json"
        for f in app_settings.test_selection.files
    }

    for file_name in allowed_files:
        file_path = os.path.join(test_path, file_name)
        if not os.path.exists(file_path):
            continue

        with open(file_path, "r", encoding="utf-8") as f:
            selected_tests.update(json.load(f))


elif mode == "by_tag":
    tags = set(app_settings.test_selection.tags)

    for test_id, testcase in all_tests.items():
        if tags.intersection(testcase.get("tags", [])):
            selected_tests[test_id] = testcase


elif mode == "by_id":
    ids = set(app_settings.test_selection.ids)

    for test_id, testcase in all_tests.items():
        if test_id in ids:
            selected_tests[test_id] = testcase

else:
    selected_tests = all_tests

# ---------------- EXECUTE TESTS ---------------- #

for test_id, testcase in selected_tests.items():
    test_executor(
        test_id=test_id,
        test_title=testcase["test_title"],
        test_steps=testcase["test_steps"],
        test_data=testcase.get("test_data", {}),
        outcome=testcase.get("outcome", "")
    )