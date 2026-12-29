import logging
import os

from google import genai
from google.genai import types

from models import PingGeminiResponse

logger = logging.getLogger(__name__)

DEFAULT_MODEL = "gemini-3.5-flash-lite"
REQUEST_TIMEOUT_MS = 30_000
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
        with genai.Client(
            api_key=api_key,
            http_options=types.HttpOptions(timeout=REQUEST_TIMEOUT_MS),
        ) as client:
            response = client.models.generate_content(
                model=model_name, contents=prompt
            )
        # .text is None when the response has no text (e.g. blocked).
        if not response.text:
            raise ValueError("Gemini returned no text")
        return response.text.strip()
    except Exception as exc:
        logger.exception("Gemini request failed")
        raise GeminiError(
            "Gemini API request failed. Check the backend logs for details."
        ) from exc
