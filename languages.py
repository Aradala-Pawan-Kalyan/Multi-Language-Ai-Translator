

# Display name -> ISO 639-1 code (used for langdetect / prompting)
LANGUAGES = {
    "English": "en",
    "Hindi": "hi",
    "Telugu": "te",
    "Tamil": "ta",
    "Kannada": "kn",
    "Malayalam": "ml",
    "Marathi": "mr",
    "Gujarati": "gu",
    "Punjabi": "pa",
    "Bengali": "bn",
    "Odia": "or",
    "Urdu": "ur",
    "French": "fr",
    "Spanish": "es",
    "German": "de",
    "Italian": "it",
    "Portuguese": "pt",
    "Russian": "ru",
    "Japanese": "ja",
    "Chinese": "zh-cn",
    "Korean": "ko",
    "Arabic": "ar",
}

MANDATORY_LANGUAGES = ["English", "Hindi", "Telugu"]

LANGUAGE_NAMES = list(LANGUAGES.keys())

CODE_TO_NAME = {v: k for k, v in LANGUAGES.items()}
