# UpStartInterns – Task 02: Structured Output

## Project
**Reliable JSON output for college-level ECE study notes**

This small Python project asks a model for structured ECE study-note data, parses the JSON, validates it against a JSON Schema, rejects invalid output, and retries with a repair instruction.

## Files
- `structured_output.py` – Python script, typed output definition, validation, retry/repair logic, and runnable mock demonstration.
- `ece_notes_schema.json` – standalone JSON Schema describing the required output.
- `requirements.txt` – dependency list.

## Requirements
Python 3.10 or newer.

Install:
```bash
pip install -r requirements.txt
```

Run:
```bash
python structured_output.py
```

The built-in mock deliberately returns an invalid object on its first attempt (only one section). The validator rejects it. The retry/repair path then returns a corrected object with two sections, and the script prints the validated JSON. This demonstration does not need an API key.

## Schema contract
The output must contain:
- `subject`: string
- `topic`: string
- `academic_level`: exactly `Undergraduate ECE`
- `sections`: array of at least two objects, each with `heading` and `content`
- `key_equations`: array of strings
- `applications`: array with at least one string
- `summary`: string

Unknown fields are rejected. Required fields, data types, minimum lengths, and allowed academic level are checked.

## Validation and failure handling
1. The model response is parsed with Python's JSON parser.
2. Invalid JSON is rejected.
3. Valid JSON is checked against the JSON Schema using `jsonschema`.
4. If validation fails, the error is sent back in a repair prompt.
5. The script retries up to three times by default.
6. If all attempts fail, it raises `OutputValidationError`; invalid data is never returned as success.

## Connecting a real model
Replace `mock_model(prompt, previous_error)` with a function that sends `prompt` to the AI model and returns the model's raw text response. Keep the `generate_valid_output` and `validate_output` functions unchanged. Do not place API keys directly in public source code; use environment variables.

## Example topic
`CMOS Inverter` (VLSI Design).

## Test evidence
The included mock run demonstrates:
- Attempt 1 rejected because `sections` contains fewer than two items.
- Attempt 2 repaired and accepted.
- Final result is a JSON object that passes the schema.

**Note:** The mock is a reproducible demonstration of the validation workflow. It is not a live AI API integration.
