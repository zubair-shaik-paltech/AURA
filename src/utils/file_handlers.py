import json
from pathlib import Path

def read_text_file(file_path: str | Path):
    with open(file_path, "r") as f:
        return f.read()
    
    return None

def read_json_file(file_path: str | Path):
    return json.load(open(file_path, "r"))

def write_json_file(data, file_path: str | Path):
    with open(file_path, "w") as f:
        json.dump(data, f)