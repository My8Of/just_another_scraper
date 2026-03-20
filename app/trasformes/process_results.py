import ast
import json
import os
import re
import uuid
from datetime import datetime

from app.utils.logger import ColorLogger

logger = ColorLogger()


def is_potentially_json(text: str) -> bool:
    """Check if text looks like it's trying to be JSON."""
    return text.startswith("{") or text.startswith("[")


def fix_truncated_json(text: str) -> str:
    """Attempt to close unclosed JSON brackets and remove trailing commas."""
    stack = []
    in_string = False
    escape = False

    for char in text:
        if escape:
            escape = False
            continue
        if char == "\\":
            escape = True
            continue
        if char == '"':
            in_string = not in_string
            continue

        if not in_string:
            if char in "{[":
                stack.append(char)
            elif char == "}":
                if stack and stack[-1] == "{":
                    stack.pop()
            elif char == "]":
                if stack and stack[-1] == "[":
                    stack.pop()

    # Remove trailing commas and whitespaces
    text = text.rstrip()
    if text.endswith(","):
        text = text[:-1]

    # Autoclose missing brackets
    while stack:
        char = stack.pop()
        if char == "{":
            text += "}"
        elif char == "[":
            text += "]"

    return text


def try_parse_json(text: str) -> tuple[Any, bool]:
    """Attempt to parse as JSON. Try to autofix common issues."""
    text = text.strip()
    if not text:
        return None, False

    # Fast path for valid JSON
    try:
        return json.loads(text), True
    except Exception:
        pass

    if is_potentially_json(text):
        # Apply truncation fix
        fixed_text = fix_truncated_json(text)

        # Try again with standard json parser
        try:
            return json.loads(fixed_text), True
        except Exception:
            pass

        # Slower path: try fixing Python-like dict strings or slightly malformed JSON
        try:
            # Replace javascript/json literals to python
            py_text = re.sub(r"\btrue\b", "True", fixed_text)
            py_text = re.sub(r"\bfalse\b", "False", py_text)
            py_text = re.sub(r"\bnull\b", "None", py_text)

            # literal_eval handles single quotes, trailing commas, etc.
            parsed = ast.literal_eval(py_text)
            if isinstance(parsed, (dict, list)):
                return parsed, True
        except Exception:
            # We tried
            logger.warning(f"[GIVE UP] Failed to fix JSON: {text}")

    return text, False


def process_results():
    base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
    input_file_path = os.path.join(base_dir, "jsons", "resultado.txt")
    output_file_path = os.path.join(base_dir, "jsons", "classified_results.json")

    if not os.path.exists(input_file_path):
        print(f"Input file not found at {input_file_path}")
        return

    with open(input_file_path, "r", encoding="utf-8") as f:
        content = f.read()

    # Split by the exact divider string
    divider = "#####################################"
    snippets = content.split(divider)

    classified_content = []

    for snippet in snippets:
        snippet_text = snippet.strip()
        if not snippet_text:
            continue

        parsed_data, is_json = try_parse_json(snippet_text)

        # Each snippet now has its own id, created_at, and content dict
        item = {
            "id": str(uuid.uuid4()),
            "created_at": datetime.now().isoformat(),
            "content": {
                "type": "json" if is_json else "plain_text",
                "text": parsed_data if is_json else snippet_text,
            },
        }
        classified_content.append(item)

    os.makedirs(os.path.dirname(output_file_path), exist_ok=True)
    with open(output_file_path, "w", encoding="utf-8") as f:
        # Save as a list of those objects
        json.dump(classified_content, f, ensure_ascii=False, indent=2)

    print(f"Successfully processed {len(classified_content)} snippets.")
    print(f"Saved to {output_file_path}")


if __name__ == "__main__":
    process_results()
