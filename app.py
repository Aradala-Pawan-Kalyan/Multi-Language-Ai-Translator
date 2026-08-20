# from dotenv import load_dotenv
# import os
# load_dotenv()

# print("API KEY =", os.getenv("GEMINI_API_KEY"))

from dotenv import load_dotenv
import os

import google.generativeai as genai

# Load variables from .env
load_dotenv()

# Read the API key
api_key = os.getenv("GEMINI_API_KEY")

# Configure Gemini
genai.configure(api_key=api_key)
print("API Key:", api_key)

import time
import streamlit as st
# from dotenv import load_dotenv

from src.languages import LANGUAGE_NAMES, MANDATORY_LANGUAGES
from src.translator_engine import TranslationEngine, detect_language

# load_dotenv()

st.set_page_config(
    page_title="Multi-Language AI Translator with Cultural Context",
    page_icon="🌐",
    layout="wide",
)

if "history" not in st.session_state:
    st.session_state.history = []          # list of past turns (for context continuity)
# if "engine" not in st.session_state:
    st.session_state.engine = TranslationEngine()
if "result" not in st.session_state:
    st.session_state.result = None
if "dark_mode" not in st.session_state:
    st.session_state.dark_mode = False

engine: TranslationEngine = st.session_state.engine

# ---------------------------------------------------------------- styling --
DARK_CSS = """
<style>
.stApp { background-color: #0e1117; color: #f0f0f0; }
</style>
"""
if st.session_state.dark_mode:
    st.markdown(DARK_CSS, unsafe_allow_html=True)

# ------------------------------------------------------------------ header --
top_l, top_r = st.columns([5, 1])
with top_l:
    st.title("🌐 Multi-Language AI Translator with Cultural Context")
    st.caption("Translate naturally. Understand the culture behind the words.")
with top_r:
    st.session_state.dark_mode = st.toggle("🌙 Dark mode", value=st.session_state.dark_mode)

if not engine.live:
    st.info(
        "**Demo mode** — no `GEMINI_API_KEY` found. The UI is fully interactive, but "
        "translations are placeholders. Add your key to a `.env` file to enable live "
        "Gemini-powered translation (see README.md).",
        icon="ℹ️",
    )

st.divider()

left, right = st.columns([1, 1.3], gap="large")

# ================================================================== LEFT ===
with left:
    st.subheader("Input")

    source_text = st.text_area(
        "Text to translate",
        height=180,
        placeholder="Type or paste text here...",
        key="source_text_input",
    )

    lang_col1, lang_col2 = st.columns(2)
    with lang_col1:
        source_lang = st.selectbox(
            "Source language",
            options=["Auto-detect"] + LANGUAGE_NAMES,
            index=0,
        )
    with lang_col2:
        target_lang = st.selectbox(
            "Target language",
            options=LANGUAGE_NAMES,
            index=LANGUAGE_NAMES.index("Hindi"),
        )

    st.caption(f"Mandatory languages supported: {', '.join(MANDATORY_LANGUAGES)} · "
               f"{len(LANGUAGE_NAMES)} languages total")

    translate_clicked = st.button("🔄 Translate", type="primary", use_container_width=True)

    with st.expander("Conversation history (context)"):
        if st.session_state.history:
            for i, turn in enumerate(st.session_state.history[-5:], 1):
                st.markdown(f"**{i}.** _{turn['source_lang']} → {turn['target_lang']}_  \n"
                            f"{turn['source_text']}  →  {turn['translated_text']}")
            if st.button("Clear history"):
                st.session_state.history = []
                st.rerun()
        else:
            st.caption("No prior turns yet. History is used to keep pronouns and tone "
                       "consistent across a conversation.")

# ================================================================= RIGHT ===
with right:
    st.subheader("Result")

    if translate_clicked:
        if not source_text.strip():
            st.warning("Please enter some text to translate.")
        else:
            with st.spinner("Translating and analyzing cultural context..."):
                resolved_source = source_lang
                if source_lang == "Auto-detect":
                    code = detect_language(source_text)
                    resolved_source = code if code else "auto"

                start = time.time()
                try:
                    result = engine.translate(
                        source_text=source_text,
                        source_lang=resolved_source,
                        target_lang=target_lang,
                        history=st.session_state.history,
                    )
                    result["_latency"] = round(time.time() - start, 2)
                    result["_source_text"] = source_text
                    result["_source_lang"] = resolved_source
                    result["_target_lang"] = target_lang
                    st.session_state.result = result
                    st.session_state.history.append({
                        "source_lang": resolved_source,
                        "target_lang": target_lang,
                        "source_text": source_text,
                        "translated_text": result["translated_text"],
                    })
                except Exception as exc:
                    st.error(f"Translation failed: {exc}")
                    st.session_state.result = None

    result = st.session_state.result

    if result is None:
        st.caption("Your translation and cultural breakdown will appear here.")
    else:
        # Original Text
        st.markdown("**Original Text**")
        st.write(result["_source_text"])
        st.markdown("---")

        # Translated Text
        st.markdown("**Translated Text**")
        st.success(result["translated_text"])
        st.markdown("---")

        # Detected Context
        st.markdown("**Detected Context**")
        st.write(result["detected_context"] or "—")
        st.markdown("---")

        # Cultural Notes
        st.markdown("**Cultural Notes**")
        st.write(result["cultural_notes"] or "No specific cultural references detected.")
        st.markdown("---")

        # Idiom Explanation
        st.markdown("**Idiom Explanation**")
        st.write(result["idiom_explanation"] or "No idioms or proverbs detected.")
        st.markdown("---")

        # Historical / Cultural Background
        st.markdown("**Historical / Cultural Background**")
        st.write(result["historical_background"] or "No festival or historical reference detected.")
        st.markdown("---")

        # Alternative Translation
        st.markdown("**Alternative Translation**")
        st.info(result["alternative_translation"] or "—")
        st.markdown("---")

        # Confidence Score + metadata row
        c1, c2, c3 = st.columns(3)
        with c1:
            st.metric("Translation Confidence", f"{result['confidence_score']*100:.0f}%")
        with c2:
            st.metric("Register", result.get("register", "—"))
        with c3:
            st.metric("Response Time", f"{result.get('_latency', 0)} s")

        st.progress(min(max(result["confidence_score"], 0.0), 1.0))

        # Actions
        st.markdown("&nbsp;")
        a1, a2, a3 = st.columns(3)
        with a1:
            st.button("📋 Copy translation", use_container_width=True,
                       on_click=lambda: st.toast("Translation copied (use Ctrl+C on the text above)."))
        with a2:
            export_text = (
                f"Original ({result['_source_lang']}): {result['_source_text']}\n\n"
                f"Translated ({result['_target_lang']}): {result['translated_text']}\n\n"
                f"Detected Context: {result['detected_context']}\n"
                f"Cultural Notes: {result['cultural_notes']}\n"
                f"Idiom Explanation: {result['idiom_explanation']}\n"
                f"Historical Background: {result['historical_background']}\n"
                f"Alternative Translation: {result['alternative_translation']}\n"
                f"Confidence Score: {result['confidence_score']}\n"
            )
            st.download_button("⬇️ Download .txt", data=export_text,
                                file_name="translation.txt", use_container_width=True)
        with a3:
            st.download_button("⬇️ Download .json", data=str(result),
                                file_name="translation.json", use_container_width=True)
