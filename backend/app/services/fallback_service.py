import re

from app.schemas.ingest import ExtractedMemory


class FallbackService:

    ENTITY_PATTERN = re.compile(
        r"^(?P<entity>[A-Za-z][A-Za-z0-9 _-]{0,100}?)"
        r"\s+(?:uses|runs|has|is running|was upgraded)\b",
        re.IGNORECASE
    )

    UNSUPPORTED_PATTERN = re.compile(
        r"\b(?:might|could|should|would|will|may|"
        r"what if|plan to|planning to|ignore|fake|"
        r"hypothetical|not|never|no longer|"
        r"if|unless|without|instead of|but)\b",
        re.IGNORECASE
    )

    PATTERNS = {
        "python_version": (
            r"\bPython\s+(\d+(?:\.\d+){1,3})\b"
        ),
        "ram": (
            r"\b(\d+\s*(?:GB|TB|MB))\s+RAM\b"
        ),
        "operating_system": (
            r"\b((?:Ubuntu|Windows|Debian|CentOS)"
            r"\s+\d+(?:\.\d+)*)\b"
        ),
        "database_version": (
            r"\b((?:MySQL|PostgreSQL|MongoDB)"
            r"\s+\d+(?:\.\d+)*)\b"
        ),
        "redis_version": (
            r"\bRedis\s+(\d+(?:\.\d+)*)\b"
        ),
        "port": (
            r"\bport\s+(\d{1,5})\b"
        )
    }

    UPDATE_PATTERN = re.compile(
        r"^(?P<entity>[A-Za-z][A-Za-z0-9 _-]*?)"
        r"\s+was upgraded from Python\s+"
        r"(?P<previous>\d+(?:\.\d+)+)"
        r"\s+to Python\s+"
        r"(?P<current>\d+(?:\.\d+)+)"
        r"(?:\s+in\s+(?:production|development|testing))?"
        r"\.?\s*$",
        re.IGNORECASE
    )

    def extract(self, text: str) -> dict:

        memories = []
        seen = set()

        def add_memory(memory):

            key = (
                memory.entity.casefold(),
                memory.attribute,
                memory.value,
                memory.context
            )

            if key not in seen:
                seen.add(key)
                memories.append(memory)

        sentences = re.split(
            r"(?<=[.!?])\s+|\n+",
            text.strip()
        )

        for sentence in sentences:

            sentence = sentence.strip()

            if not sentence:
                continue

            if "?" in sentence:
                continue

            if self.UNSUPPORTED_PATTERN.search(sentence):
                continue

            contexts = set(
                re.findall(
                    r"\b(production|development|testing)\b",
                    sentence.lower()
                )
            )

            # Skip ambiguous multi-context statements.
            if len(contexts) > 1:
                continue

            context = next(iter(contexts), "general")

            update = self.UPDATE_PATTERN.fullmatch(
                sentence
            )

            if update:

                add_memory(
                    ExtractedMemory(
                        entity=update.group("entity"),
                        attribute="python_version",
                        value=update.group("current"),
                        context=context,
                        is_update=True,
                        previous_value=update.group("previous"),
                        evidence=sentence
                    )
                )

                continue

            # Avoid extracting both old and new values
            # from unsupported update formats.
            if re.search(
                r"\b(?:upgraded|downgraded|migrated|"
                r"increased|decreased|from)\b",
                sentence,
                re.IGNORECASE
            ):
                continue

            entity_match = self.ENTITY_PATTERN.match(
                sentence
            )

            if not entity_match:
                continue

            entity = entity_match.group("entity").strip()

            body = sentence[entity_match.end():]

            # Skip clauses that appear to introduce
            # another entity or unsupported relationship.
            if re.search(
                r"\band\s+(?!has\b|uses\b|runs\b)"
                r"[A-Za-z][A-Za-z0-9 _-]*?"
                r"\s+(?:uses|runs|has)\b",
                body,
                re.IGNORECASE
            ):
                continue

            for attribute, pattern in self.PATTERNS.items():

                matches = list(
                    re.finditer(
                        pattern,
                        body,
                        re.IGNORECASE
                    )
                )

                # Multiple values of the same property
                # may indicate ambiguity.
                if len(matches) != 1:
                    continue

                value = matches[0].group(1)

                if attribute == "port":
                    if not 1 <= int(value) <= 65535:
                        continue

                add_memory(
                    ExtractedMemory(
                        entity=entity,
                        attribute=attribute,
                        value=value,
                        context=context,
                        evidence=sentence
                    )
                )

        memories = memories[:100]

        return {
            "success": True,
            "mode": "fallback",
            "model": None,
            "extracted_count": len(memories),
            "rejected_count": 0,
            "duplicate_count": 0,
            "memories": [
                memory.model_dump()
                for memory in memories
            ]
        }