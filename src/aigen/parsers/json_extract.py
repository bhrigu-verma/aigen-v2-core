"""JSON extraction from raw LLM response text."""

from __future__ import annotations

import json
import re
from typing import Optional


def _largest_balanced_array_block(text: str) -> Optional[str]:
    """Find the largest balanced JSON array block in text."""
    best = None
    best_len = 0
    in_str = False
    esc = False
    depth = 0
    start = -1

    for i, ch in enumerate(text):
        if in_str:
            if esc:
                esc = False
            elif ch == "\\":
                esc = True
            elif ch == '"':
                in_str = False
            continue

        if ch == '"':
            in_str = True
            continue

        if ch == "[":
            if depth == 0:
                start = i
            depth += 1
        elif ch == "]" and depth > 0:
            depth -= 1
            if depth == 0 and start >= 0:
                cand = text[start : i + 1]
                if len(cand) > best_len:
                    best = cand
                    best_len = len(cand)
                start = -1

    return best


def extract_json_array(text: str) -> list[dict]:
    """Extract JSON array from potentially noisy LLM response text.
    
    Tries multiple strategies:
    1. Direct parse of stripped text
    2. Markdown code fence extraction
    3. Largest balanced bracket block
    """
    if not text:
        return []

    candidates: list[str] = [text.strip()]
    
    # Extract fenced code blocks
    fenced = re.findall(r"```(?:json)?\s*([\s\S]*?)```", text, flags=re.IGNORECASE)
    candidates.extend(c.strip() for c in fenced if c.strip())

    # Extract largest balanced array block
    largest = _largest_balanced_array_block(text)
    if largest:
        candidates.append(largest.strip())

    for cand in candidates:
        try:
            parsed = json.loads(cand)
            if isinstance(parsed, list):
                return [x for x in parsed if isinstance(x, dict)]
        except Exception:
            continue
    
    return []
