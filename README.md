# Multi-Language AI Translator with Cultural Context

A Streamlit application that translates text across 20+ languages (English,
Hindi, and Telugu mandatory) using the Gemini API orchestrated through
LangChain, and surfaces cultural notes, idiom explanations, historical/
festival background, an alternative translation, and a confidence score
alongside every translation — matching the companion IEEE paper's proposed
system design.

## Layout

**Left panel:** text input, source language, target language, Translate button.

**Right panel:** Original Text → Translated Text → Detected Context →
Cultural Notes → Idiom Explanation → Historical/Cultural Background →
Alternative Translation → Confidence Score.

## Quick start

```bash
cd translator_app
python -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt

cp .env.example .env          # then edit .env and add your Gemini API key
streamlit run app.py
```

Open the URL Streamlit prints (usually `http://localhost:8501`).

## Running without an API key

If `GEMINI_API_KEY` is not set, the app runs in **demo mode**: the full UI,
layout, and interaction flow work end-to-end, but the result fields are
clearly labeled placeholders instead of real translations. This lets you
review and customize the interface before wiring up billing/API access.

## Project structure

```
translator_app/
├── app.py                     # Streamlit UI (left/right panel layout)
├── requirements.txt
├── .env.example
├── README.md
└── src/
    ├── languages.py           # 22-language list, mandatory languages
    ├── prompt_templates.py    # schema-constrained prompt + JSON parser
    └── translator_engine.py   # LangChain + Gemini call, mock-mode fallback
```

## How it works

1. `app.py` collects the source text, source/target language, and passes the
   last 5 turns of conversation history for context continuity.
2. `translator_engine.py` builds a single schema-constrained prompt
   (`prompt_templates.py`) instructing Gemini to return one JSON object with
   translation + all cultural-context fields in a single API call.
3. LangChain (`ChatGoogleGenerativeAI` + `StrOutputParser`) sends the prompt
   and returns raw text, which is parsed into a strict schema — falling back
   gracefully if the model wraps the JSON in markdown fences.
4. Streamlit renders each field into its own labeled section in the right
   panel, plus a confidence-score progress bar, copy/download actions, and a
   collapsible conversation-history panel.

## Notes on scope

- Dark mode, download/export, and conversation history are implemented.
- Voice input, speech-to-speech, PDF export, and offline LLM mode are future
  work (see the paper's Future Work section) and are not implemented here.
- `langdetect` is used for a fast first-pass language guess when
  "Auto-detect" is selected; for ambiguous or short text this can be
  unreliable, which is a known limitation of statistical language ID.
