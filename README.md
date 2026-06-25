# AI Document Processing Tool

## Overview

This repository contains a **ready‑to‑use** Python script that reads unstructured text documents, sends the content to a Large Language Model (LLM) via a free inference API, and returns structured JSON data.

The tool demonstrates:
- Feeding complex text files into an LLM with a carefully crafted system prompt.
- Robust JSON extraction and sanitisation to handle inconsistent model outputs.
- A simple command‑line interface for quick integration into larger workflows.

## Features

- **Zero‑cost API** – Uses HuggingFace’s free inference tier (or replace with any compatible LLM endpoint).
- **Configurable system prompt** for reliable JSON formatting.
- **Automatic fallback sanitisation** for malformed JSON.
- **One‑file implementation** – No special dependencies beyond `requests`.

## Prerequisites

- Python **3.8+**
- An internet connection
- A **free HuggingFace API token** (or any other LLM API key). Create one at https://huggingface.co/settings/tokens.

## Installation

```bash
# Clone the repository (or copy the files into your project folder)
git clone https://github.com/yourusername/ai-doc-processing.git
cd ai-doc-processing

# (Optional) Create a virtual environment
python -m venv venv
source venv/bin/activate  # macOS / Linux
# .\venv\Scripts\activate  # Windows

# Install dependencies
pip install -r requirements.txt
```

## Configuration

Edit `process_documents.py` and replace the placeholder token:

```python
HF_API_TOKEN = "YOUR_HF_API_TOKEN"
```

If you prefer a different model or provider, update `HF_API_URL` accordingly and adjust the request payload if needed.

## Usage

```bash
python process_documents.py path/to/your/raw_document.txt
```

The script will:
1. Read the input file.
2. Send the content to the LLM.
3. Parse the returned JSON.
4. Save a new file alongside the input named `<input>_structured.json`.
5. Print the structured JSON to the console.

## Example

```bash
$ cat sample.txt
Alice Johnson founded Acme Corp in 2020. The company focuses on AI‑powered analytics.

$ python process_documents.py sample.txt
[INFO] Sending prompt to LLM …
[INFO] Received raw output, extracting JSON …
[SUCCESS] Structured data saved to sample_structured.json
{
  "title": "Acme Corp Overview",
  "summary": "Acme Corp, founded by Alice Johnson in 2020, provides AI‑powered analytics.",
  "entities": ["Alice Johnson", "Acme Corp"],
  "key_points": ["Founded in 2020", "AI‑powered analytics"]
}
```

## Extending the Tool

- **Custom schema** – Adjust `SYSTEM_PROMPT` to reflect your desired JSON fields.
- **Alternative LLMs** – Replace the HuggingFace endpoint with OpenAI, Anthropic, etc., and modify the request format.
- **Batch processing** – Wrap `process_file` in a loop to handle directories of documents.

## License

This example is provided under the MIT License. Feel free to adapt it for personal or commercial projects.
