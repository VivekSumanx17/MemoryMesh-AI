import os
import logging

from dotenv import load_dotenv
from google import genai
from google.genai import errors, types

load_dotenv()

logger = logging.getLogger(__name__)


class GeminiService:

    def __init__(self):
        self.api_key = os.getenv("GEMINI_API_KEY")

        self.primary_model = os.getenv(
            "GEMINI_MODEL",
            "gemini-3.5-flash-lite"
        )

        fallback_models = os.getenv(
            "GEMINI_FALLBACK_MODELS",
            ""
        )

        self.models = list(dict.fromkeys([
            self.primary_model,
            *[
                model.strip()
                for model in fallback_models.split(",")
                if model.strip()
            ]
        ]))

        if not self.api_key:
            raise ValueError("GEMINI_API_KEY is missing")

        self.client = genai.Client(
            api_key=self.api_key
        )

    def generate(self, prompt: str, json_mode: bool = False):

        if not prompt.strip():
            raise ValueError("Prompt cannot be empty")

        config = types.GenerateContentConfig(
            temperature=0.1,
            response_mime_type=(
                "application/json"
                if json_mode
                else "text/plain"
            )
        )

        last_error = None

        for model in self.models:

            try:
                response = self.client.models.generate_content(
                    model=model,
                    contents=prompt,
                    config=config
                )

                if not response.text:
                    raise RuntimeError(
                        "Gemini returned an empty response"
                    )

                return {
                    "success": True,
                    "model": model,
                    "text": response.text
                }

            except errors.APIError as exc:
                last_error = exc

                error_message = str(
                    getattr(exc, "message", "Unknown error")
                )

                if self.api_key:
                    error_message = error_message.replace(
                        self.api_key,
                        "[REDACTED]"
                    )

                logger.warning(
                    "Gemini model %s failed | Code: %s | Detail: %s",
                    model,
                    exc.code,
                    error_message
                )

                if exc.code not in (
                    404, 429, 500, 502, 503, 504
                ):
                    raise

            except RuntimeError as exc:
                last_error = exc

                logger.warning(
                    "Empty response from model %s",
                    model
                )

        raise RuntimeError(
            "All configured Gemini models failed"
        ) from last_error