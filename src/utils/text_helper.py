import re

def to_snake_case(text: str) -> str:
    text = text.lower()
    text = re.sub(r"[^a-z0-9]+", "_", text)
    return text.strip("_")


def to_upper_snake_case(text: str) -> str:
    return to_snake_case(text).upper()