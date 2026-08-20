

import json
import re

RESPONSE_SCHEMA_KEYS = [
    "translated_text",
    "detected_context",
    "cultural_notes",
    "idiom_explanation",
    "historical_background",
    "alternative_translation",
    "confidence_score",
    "register",
]

TRANSLATION_PROMPT = """You are an expert multilingual translator and cultural consultant.

Translate the SOURCE TEXT from {source_lang} to {target_lang}, and analyze it for
cultural, idiomatic, and historical context. Use the CONVERSATION HISTORY (if any)
to resolve pronouns, topics, and tone consistently across turns.

CONVERSATION HISTORY:
{history_block}

SOURCE TEXT ({source_lang}):
{source_text}

Respond with ONLY a single valid JSON object (no markdown fences, no commentary)
with exactly these keys:

{{
  "translated_text": "<natural, fluent translation into {target_lang}>",
  "detected_context": "<one sentence describing the situation/intent of the text>",
  "cultural_notes": "<cultural references detected and a short explanation, or empty string if none>",
  "idiom_explanation": "<any idiom/proverb detected, translated meaning, and literal meaning, or empty string if none>",
  "historical_background": "<festival, tradition, or historical reference explanation, or empty string if none>",
  "alternative_translation": "<one alternative phrasing reflecting a different tone/register>",
  "confidence_score": <float between 0 and 1>,
  "register": "<'Formal' or 'Informal'>"
}}

Do not fabricate cultural content: if no idiom, festival, or historical reference is
present, return an empty string for that field rather than inventing one.
"""


def build_prompt(source_text: str, source_lang: str, target_lang: str, history=None) -> str:
    history = history or []
    if history:
        history_block = "\n".join(
            f"- ({turn['source_lang']}->{turn['target_lang']}) {turn['source_text']} => {turn['translated_text']}"
            for turn in history[-5:]
        )
    else:
        history_block = "(none)"

    return TRANSLATION_PROMPT.format(
        source_lang=source_lang,
        target_lang=target_lang,
        source_text=source_text,
        history_block=history_block,
    )


def parse_response(raw_text: str) -> dict:
    """Parse the model's JSON response, with a regex fallback for
    responses that include stray markdown fences or leading text."""
    text = raw_text.strip()

    # Strip markdown code fences if present
    text = re.sub(r"^```(?:json)?\s*", "", text)
    text = re.sub(r"\s*```$", "", text)

    try:
        data = json.loads(text)
    except json.JSONDecodeError:
        match = re.search(r"\{.*\}", text, re.DOTALL)
        if not match:
            raise ValueError("Could not locate JSON object in model response.")
        data = json.loads(match.group(0))

    result = {key: data.get(key, "") for key in RESPONSE_SCHEMA_KEYS}
    try:
        result["confidence_score"] = float(result["confidence_score"])
    except (TypeError, ValueError):
        result["confidence_score"] = 0.0
    return result
