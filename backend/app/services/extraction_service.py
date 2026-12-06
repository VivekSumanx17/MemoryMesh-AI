import logging
import re

from pydantic import ValidationError
from google.genai import errors

from app.services.gemini_service import GeminiService
from app.services.fallback_service import FallbackService
from app.prompts.extraction_prompt import build_extraction_prompt
from app.schemas.ingest import ExtractedMemory, ExtractionResult


logger = logging.getLogger(__name__)


ATTRIBUTE_ALIASES = {
    "python": "python_version",
    "python_ver": "python_version",
    "os": "operating_system",
    "os_version": "operating_system",
    "ram_size": "ram",
    "ram_capacity": "ram",
    "memory_size": "ram",
    "database": "database_engine",
    "db_engine": "database_engine",
    "db_version": "database_version",
    "server_ip": "ip_address",
    "ip": "ip_address",
    "location": "server_location",
    "cpu_count": "cpu_cores",
    "number_of_cpu_cores": "cpu_cores"
}


class ExtractionService:

    def __init__(self):
        self.gemini = None
        self.fallback = FallbackService()

    @staticmethod
    def normalize_attribute(attribute: str) -> str:

        attribute = attribute.lower().strip()

        attribute = re.sub(
            r"[^a-z0-9]+",
            "_",
            attribute
        ).strip("_")

        return ATTRIBUTE_ALIASES.get(
            attribute,
            attribute
        )

    @staticmethod
    def normalize_text(text: str) -> str:

        return " ".join(text.split())

    def verify_evidence(
        self,
        memory: ExtractedMemory,
        original_text: str
    ) -> bool:

        evidence = self.normalize_text(
            memory.evidence
        )

        original = self.normalize_text(
            original_text
        )

        return bool(evidence) and evidence in original

    def remove_duplicates(
        self,
        memories: list[ExtractedMemory]
    ) -> list[ExtractedMemory]:

        unique_memories = []
        seen = set()

        for memory in memories:

            key = (
                memory.entity.casefold(),
                memory.attribute,
                memory.value,
                memory.context.casefold(),
                memory.is_update,
                memory.previous_value
            )

            if key not in seen:

                seen.add(key)
                unique_memories.append(memory)

        return unique_memories

    def _extract_with_gemini(self, text: str) -> dict:

        if self.gemini is None:
            self.gemini = GeminiService()

        prompt = build_extraction_prompt(text)

        result = self.gemini.generate(
            prompt,
            json_mode=True
        )

        try:

            validated = ExtractionResult.model_validate_json(
                result["text"]
            )

        except ValidationError as exc:

            logger.error(
                "Gemini returned invalid extraction data"
            )

            raise ValueError(
                "AI extraction response failed validation"
            ) from exc

        accepted_memories = []
        rejected_count = 0

        for memory in validated.memories:

            memory.attribute = self.normalize_attribute(
                memory.attribute
            )

            if not self.verify_evidence(memory, text):

                rejected_count += 1

                logger.warning(
                    "Rejected unsupported evidence for %s.%s",
                    memory.entity,
                    memory.attribute
                )

                continue

            accepted_memories.append(memory)

        unique_memories = self.remove_duplicates(
            accepted_memories
        )

        duplicate_count = (
            len(accepted_memories)
            - len(unique_memories)
        )

        return {
            "success": True,
            "mode": "gemini",
            "model": result["model"],
            "extracted_count": len(unique_memories),
            "rejected_count": rejected_count,
            "duplicate_count": duplicate_count,
            "memories": [
                memory.model_dump()
                for memory in unique_memories
            ]
        }

    def extract(
        self,
        text: str,
        mode: str = "gemini"
    ) -> dict:

        text = text.strip()

        if not text:
            raise ValueError(
                "Input text cannot be empty"
            )

        if len(text) > 20000:
            raise ValueError(
                "Input text exceeds maximum length"
            )

        if mode == "fallback":
            return self.fallback.extract(text)

        if mode != "gemini":
            raise ValueError(
                "Unsupported extraction mode"
            )

        try:

            return self._extract_with_gemini(text)

        except (
            RuntimeError,
            errors.APIError,
            ValueError,
            ConnectionError,
            TimeoutError
        ) as exc:

            logger.warning(
                "Gemini extraction failed (%s). "
                "Switching to local fallback.",
                type(exc).__name__
            )

            return self.fallback.extract(text)