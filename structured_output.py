"""
UpStartInterns Task 02 – Structured Output
A small, typed JSON pipeline for college-level ECE study notes.

Run:
    pip install -r requirements.txt
    python structured_output.py

The included mock_model demonstrates validation + retry without an API key.
To connect a real AI model, replace mock_model with a function that accepts
(prompt: str, previous_error: str | None) and returns the model's raw text.
"""
from __future__ import annotations

import json
from typing import Any, Callable, TypedDict
from jsonschema import Draft202012Validator

SCHEMA: dict[str, Any] = {
    "$schema": "https://json-schema.org/draft/2020-12/schema",
    "title": "ECEStudyNotes",
    "type": "object",
    "additionalProperties": False,
    "required": [
        "subject", "topic", "academic_level", "sections",
        "key_equations", "applications", "summary"
    ],
    "properties": {
        "subject": {"type": "string", "minLength": 2},
        "topic": {"type": "string", "minLength": 3},
        "academic_level": {"type": "string", "enum": ["Undergraduate ECE"]},
        "sections": {
            "type": "array", "minItems": 2,
            "items": {
                "type": "object",
                "additionalProperties": False,
                "required": ["heading", "content"],
                "properties": {
                    "heading": {"type": "string", "minLength": 2},
                    "content": {"type": "string", "minLength": 10}
                }
            }
        },
        "key_equations": {"type": "array", "items": {"type": "string"}},
        "applications": {
            "type": "array", "minItems": 1,
            "items": {"type": "string", "minLength": 3}
        },
        "summary": {"type": "string", "minLength": 20}
    }
}

class ECEStudyNotes(TypedDict):
    subject: str
    topic: str
    academic_level: str
    sections: list[dict[str, str]]
    key_equations: list[str]
    applications: list[str]
    summary: str

class OutputValidationError(Exception):
    """Raised when the model output cannot be parsed or does not match schema."""

def validate_output(raw_text: str) -> ECEStudyNotes:
    """Parse JSON and reject it unless it matches the complete schema."""
    try:
        data = json.loads(raw_text)
    except json.JSONDecodeError as exc:
        raise OutputValidationError(f"Invalid JSON: {exc.msg} at character {exc.pos}") from exc

    errors = sorted(
        Draft202012Validator(SCHEMA).iter_errors(data),
        key=lambda err: list(map(str, err.absolute_path))
    )
    if errors:
        details = "; ".join(
            f"{'/'.join(map(str, err.absolute_path)) or 'root'}: {err.message}"
            for err in errors
        )
        raise OutputValidationError(details)
    return data  # type: ignore[return-value]

ModelCall = Callable[[str, str | None], str]

def generate_valid_output(
    topic: str,
    model_call: ModelCall,
    max_attempts: int = 3
) -> ECEStudyNotes:
    """
    Ask the model for JSON, validate it, then retry with a repair instruction
    if parsing or schema validation fails. Never returns unvalidated data.
    """
    if max_attempts < 1:
        raise ValueError("max_attempts must be at least 1")

    prompt = f"""
Create college-level study notes for the ECE topic: {topic}

Return ONLY one JSON object. It must match this structure exactly:
{json.dumps(SCHEMA, indent=2)}

Requirements:
- academic_level must be exactly "Undergraduate ECE".
- Include at least two sections, one or more applications, and a useful summary.
- Use accurate technical explanations. Do not invent equations; use an empty
  key_equations array if no equation is essential.
- No Markdown fences and no text before or after the JSON.
""".strip()

    previous_error: str | None = None
    last_raw = ""
    for attempt in range(1, max_attempts + 1):
        last_raw = model_call(prompt, previous_error)
        try:
            return validate_output(last_raw)
        except OutputValidationError as exc:
            previous_error = str(exc)
            print(f"Attempt {attempt} rejected: {previous_error}")
            if attempt < max_attempts:
                prompt = (
                    "REPAIR YOUR PREVIOUS RESPONSE. Return a corrected JSON object "
                    "only. It must satisfy the schema and all required fields. "
                    f"Validation error: {previous_error}\n"
                    f"Previous response:\n{last_raw}\n"
                    f"Required schema:\n{json.dumps(SCHEMA, indent=2)}"
                )

    raise OutputValidationError(
        f"Model failed validation after {max_attempts} attempts. Last error: {previous_error}"
    )

# Demonstration model: first response is deliberately invalid; second is valid.
# This makes the retry/repair path reproducible without an API key.
def mock_model(prompt: str, previous_error: str | None) -> str:
    if previous_error is None:
        return json.dumps({
            "subject": "VLSI Design",
            "topic": "CMOS Inverter",
            "academic_level": "Undergraduate ECE",
            "sections": [{"heading": "Working", "content": "The PMOS and NMOS transistors operate as complementary pull-up and pull-down devices."}],
            "key_equations": [],
            "applications": ["Digital logic circuits"],
            "summary": "A CMOS inverter produces the logical complement of its input."
        })  # Invalid: schema requires at least two sections.
    return json.dumps({
        "subject": "VLSI Design",
        "topic": "CMOS Inverter",
        "academic_level": "Undergraduate ECE",
        "sections": [
            {"heading": "Structure", "content": "A CMOS inverter contains one PMOS and one NMOS transistor connected in a complementary arrangement."},
            {"heading": "Working", "content": "For a low input, PMOS pulls the output high; for a high input, NMOS pulls the output low."}
        ],
        "key_equations": [],
        "applications": ["Digital logic circuits", "VLSI systems"],
        "summary": "A CMOS inverter is a NOT gate built from complementary PMOS and NMOS transistors."
    })

def main() -> None:
    result = generate_valid_output("CMOS Inverter", mock_model, max_attempts=3)
    print("\nSUCCESS: validated structured output")
    print(json.dumps(result, indent=2, ensure_ascii=False))

if __name__ == "__main__":
    main()
