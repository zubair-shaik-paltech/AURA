# src/stage0/normalizer.py

import re
from typing import List

def normalize_and_chunk(text: str) -> List[str]:
    """
    Splits requirement text into meaningful atomic chunks.
    """
    # normalize whitespace
    text = re.sub(r"\s+", " ", text.strip())

    # split on sentence-like boundaries
    raw_chunks = re.split(r"\.\s+|\n+", text)

    chunks = []
    buffer = ""

    for chunk in raw_chunks:
        chunk = chunk.strip()
        if not chunk:
            continue

        # merge dependent short sentences
        if len(chunk) < 40:
            buffer += " " + chunk
        else:
            if buffer:
                chunks.append(buffer.strip())
                buffer = ""
            chunks.append(chunk)

    if buffer:
        chunks.append(buffer.strip())

    return chunks

def chunk_list(lst, chunk_size):
    """Divide the list into chunks of the given size."""
    for i in range(0, len(lst), chunk_size):
        yield lst[i:i + chunk_size]


if __name__=="__main__":

    with open("data/requirements/login.txt", "r") as f:
        text = f.read()
        print(normalize_and_chunk(text))