
# import langchain
from dotenv import load_dotenv
load_dotenv()

import os
import random

from src.prompt_templates import build_prompt, parse_response

try:
    from langdetect import detect as _langdetect_detect
except ImportError:  # optional dependency
    _langdetect_detect = None


def detect_language(text: str) -> str:
    """Best-effort language code detection; returns '' if unavailable."""
    if not text.strip() or _langdetect_detect is None:
        return ""
    try:
        return _langdetect_detect(text)
    except Exception:
        return ""


class TranslationEngine:
    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY", "").strip()
        self.live = bool(self.api_key)
        self._chain = None
        if self.live:
            self._init_chain()

    def _init_chain(self):
        """Build the LangChain chain wrapping the Gemini chat model."""
        try:
            from langchain_google_genai import ChatGoogleGenerativeAI
            from langchain_core.prompts import PromptTemplate
            from langchain_core.output_parsers import StrOutputParser

            model = ChatGoogleGenerativeAI(
    model="gemini-flash-latest",
    google_api_key=self.api_key,
    temperature=0.3,
)
            prompt = PromptTemplate.from_template("{raw_prompt}")
            self._chain = prompt | model | StrOutputParser()
        except Exception as exc:
            print("=" * 60)
            print("GEMINI INITIALIZATION ERROR")
            print(exc)
            print("=" * 60)
            self.live = False
            self._init_error = str(exc)

    def translate(self, source_text: str, source_lang: str, target_lang: str, history=None) -> dict:
        prompt = build_prompt(source_text, source_lang, target_lang, history)

        if self.live and self._chain is not None:
            raw = self._chain.invoke({"raw_prompt": prompt})
            return parse_response(raw)

        return self._mock_translate(source_text, source_lang, target_lang)

    # ------------------------------------------------------------------
    # Mock mode: deterministic, clearly-labeled placeholder output so the
    # UI can be demonstrated end-to-end with zero configuration.
    # ------------------------------------------------------------------
    def _mock_translate(self, source_text: str, source_lang: str, target_lang: str) -> dict:
        return {
            "translated_text": f"[DEMO MODE — no GEMINI_API_KEY set] Translation of \"{source_text}\" "
                                f"from {source_lang} to {target_lang} would appear here.",
            "detected_context": "Demo mode: connect a Gemini API key to see real context detection.",
            "cultural_notes": "Demo mode: cultural references detected in the source text would be listed here.",
            "idiom_explanation": "Demo mode: idioms/proverbs and their meanings would be explained here.",
            "historical_background": "Demo mode: festival, tradition, or historical background would appear here.",
            "alternative_translation": "Demo mode: an alternative phrasing/tone would appear here.",
            "confidence_score": round(random.uniform(0.85, 0.97), 2),
            "register": random.choice(["Formal", "Informal"]),
        }
