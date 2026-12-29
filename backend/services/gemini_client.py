import logging
import os

import google.generativeai as genai

from models import PingGeminiResponse

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
REQUEST_TIMEOUT_SECONDS = 30
PING_PROMPT = "Reply with one short, friendly sentence confirming you are online."


class GeminiError(Exception):
    """A Gemini call failed. The message is safe to return to the client."""


def ping() -> PingGeminiResponse:
    model_name = os.getenv("GEMINI_MODEL") or DEFAULT_MODEL
    return PingGeminiResponse(
        model=model_name, message=_generate(model_name, PING_PROMPT)
    )


def _generate(model_name: str, prompt: str) -> str:
    api_key = os.getenv("GEMINI_API_KEY")
    if not api_key:
        raise GeminiError("GEMINI_API_KEY is not set. Add it to backend/.env.")

    try:
        genai.configure(api_key=api_key)
        response = genai.GenerativeModel(model_name).generate_content(
            prompt, request_options={"timeout": REQUEST_TIMEOUT_SECONDS}
        )
        # .text raises ValueError when the response has no text (e.g. blocked).
        return response.text.strip()
    except Exception as exc:
        logger.exception("Gemini request failed")
        raise GeminiError(
            "Gemini API request failed. Check the backend logs for details."
        ) from exc
