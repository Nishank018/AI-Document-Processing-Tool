# process_documents.py
"""
AI Document Processing Tool
---------------------------

This script reads raw text documents, sends their contents to a large language model (LLM)
via a free inference API, and returns structured JSON data.

Features
- Simple command‑line interface
- Configurable system prompt for consistent output
- Robust JSON parsing with fallback sanitisation
- Example using the HuggingFace Inference API (free tier) – replace with your own API key

Usage
------
```bash
python process_documents.py <input_file.txt>
```

The script will print a formatted JSON object to stdout and also save it to
`<input_file>_structured.json`.
"""

import sys
import json
import os
import re
import argparse
import requests
from typing import Any, Dict

# ---------------------------- Configuration ----------------------------
# Free LLM API endpoint (HuggingFace inference API). You can replace this
# with any other provider that accepts POST JSON with a "inputs" field.
HF_API_URL = "https://api-inference.huggingface.co/models/mistralai/Mistral-7B-Instruct-v0.2"
# Insert your free HuggingFace API token here. The token can be generated at
# https://huggingface.co/settings/tokens (free tier). Keep it secret!
HF_API_TOKEN = "YOUR_HF_API_TOKEN"

# System prompt to steer the model toward producing strict JSON output.
SYSTEM_PROMPT = (
    "You are an AI assistant that extracts structured information from a given text. "
    "Return the result as a JSON object matching the following schema: "
    "{\"title\": string, \"summary\": string, \"entities\": [string], "
    "\"key_points\": [string]}. "
    "If any field is missing, use an empty string or an empty list. "
    "Do not include any explanations outside the JSON."
)

# ---------------------------- Helper Functions ----------------------------

def call_hf_api(prompt: str) -> str:
    """Send the prompt to HuggingFace Inference API and return raw model output."""
    headers = {"Authorization": f"Bearer {HF_API_TOKEN}"}
    payload = {"inputs": prompt, "parameters": {"max_new_tokens": 500, "temperature": 0.2}}
    response = requests.post(HF_API_URL, headers=headers, json=payload)
    response.raise_for_status()
    # The API returns a list of generated texts; we join them.
    result = response.json()
    if isinstance(result, list) and result:
        return result[0].get("generated_text", "")
    return str(result)


def build_prompt(document: str) -> str:
    """Combine system prompt and user document into a single LLM prompt."""
    return f"""<system>{SYSTEM_PROMPT}</system>\n\n<user>{document}</user>"""


def extract_json(raw_output: str) -> Dict[str, Any]:
    """Attempt to locate a JSON object in the model's raw output.

    The model may prepend or append extra text. This function uses a regex to
    find the first substring that looks like JSON and then parses it. If parsing
    fails, it sanitises common issues (trailing commas, single quotes, etc.)
    before a second attempt.
    """
    # Find the first { ... } block.
    json_match = re.search(r"\{.*\}", raw_output, re.DOTALL)
    if not json_match:
        raise ValueError("No JSON object found in model output.")
    candidate = json_match.group(0)

    # Try direct parsing.
    try:
        return json.loads(candidate)
    except json.JSONDecodeError:
        # Basic sanitisation: replace single quotes, remove trailing commas.
        sanitized = candidate.replace("'", '"')
        sanitized = re.sub(r",\s*}", "}", sanitized)
        sanitized = re.sub(r",\s*]", "]", sanitized)
        return json.loads(sanitized)


def process_file(input_path: str) -> None:
    """Read a file, send its content to the LLM, and write structured JSON."""
    with open(input_path, "r", encoding="utf-8") as f:
        document = f.read()

    prompt = build_prompt(document)
    print("[INFO] Sending prompt to LLM …")
    raw_output = call_hf_api(prompt)
    print("[INFO] Received raw output, extracting JSON …")
    structured = extract_json(raw_output)

    # Output file path
    base, _ = os.path.splitext(input_path)
    output_path = f"{base}_structured.json"
    with open(output_path, "w", encoding="utf-8") as out_f:
        json.dump(structured, out_f, ensure_ascii=False, indent=2)
    print(f"[SUCCESS] Structured data saved to {output_path}")
    print(json.dumps(structured, ensure_ascii=False, indent=2))


def main() -> None:
    parser = argparse.ArgumentParser(description="AI Document Processing Tool")
    parser.add_argument("input_file", help="Path to the raw text document")
    args = parser.parse_args()
    if not os.path.isfile(args.input_file):
        sys.exit(f"Error: File not found – {args.input_file}")
    process_file(args.input_file)


if __name__ == "__main__":
    main()
