"""Small client for the Gemini chat endpoint, kept free of Streamlit so it can be tested."""

import os

import requests

GEMINI_URL = "https://generativelanguage.googleapis.com/v1beta/openai/chat/completions"
DEFAULT_MODEL = "gemini-3.6-flash"
# Gemini 3 models think before they answer, so a full roster analysis can take a while.
TIMEOUT_SECONDS = 120


class GeminiError(Exception):
    """The request failed. The message is written to be shown in the app."""


def get_model():
    """Return the model to use: GEMINI_MODEL if it is set, otherwise the default."""
    return os.getenv("GEMINI_MODEL", "").strip() or DEFAULT_MODEL


def ask_gemini(prompt):
    """Send one prompt to Gemini and return the reply text, or raise GeminiError."""
    api_key = os.getenv("GEMINI_API_KEY", "").strip()
    if not api_key:
        raise GeminiError("GEMINI_API_KEY is not set. See the README for setup steps.")

    model = get_model()
    try:
        response = requests.post(
            GEMINI_URL,
            headers={"Authorization": f"Bearer {api_key}"},
            json={"model": model, "messages": [{"role": "user", "content": prompt}]},
            timeout=TIMEOUT_SECONDS,
        )
    except requests.RequestException as e:
        raise GeminiError(f"Could not reach Gemini: {e}") from e

    if response.status_code == 404:
        raise GeminiError(
            f"Gemini does not offer the model '{model}'. It may have been retired. "
            "Set GEMINI_MODEL to a current model and restart the app."
        )
    if response.status_code != 200:
        raise GeminiError(f"Gemini error {response.status_code}: {response.text}")

    try:
        content = response.json()["choices"][0]["message"]["content"]
    except (ValueError, KeyError, IndexError, TypeError) as e:
        raise GeminiError("Gemini sent a reply the app could not read.") from e
    if not content:
        raise GeminiError("Gemini sent an empty reply. Try again.")
    return content
