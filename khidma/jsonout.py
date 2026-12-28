"""Read the JSON object out of a model's reply."""
from __future__ import annotations

import json
import re


def first_json(text: str) -> dict | None:
    """The first JSON object in the text, ignoring reasoning blocks and code fences. None if there is none."""
    text = re.sub(r"<think>.*?</think>", "", text or "", flags=re.S)
    dec = json.JSONDecoder()
    for m in re.finditer(r"\{", text):
        try:
            obj, _ = dec.raw_decode(text[m.start():])
        except json.JSONDecodeError:
            continue
        if isinstance(obj, dict):
            return obj
    return None
