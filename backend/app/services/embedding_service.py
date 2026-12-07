import os
import math
from functools import lru_cache


def semantic_available():
    return bool(
        os.getenv("GEMINI_API_KEY")
        and os.getenv("GEMINI_EMBEDDING_MODEL")
    )


@lru_cache(maxsize=2048)
def embed_text(text, model):
    from google import genai

    client = genai.Client(
        api_key=os.environ["GEMINI_API_KEY"]
    )

    response = client.models.embed_content(
        model=model,
        contents=text
    )

    return tuple(response.embeddings[0].values)


def cosine_similarity(a, b):
    if not a or not b or len(a) != len(b):
        return 0.0

    dot = sum(x * y for x, y in zip(a, b))
    norm_a = math.sqrt(sum(x * x for x in a))
    norm_b = math.sqrt(sum(y * y for y in b))

    if not norm_a or not norm_b:
        return 0.0

    return max(0.0, min(1.0, dot / (norm_a * norm_b)))


def get_semantic_scores(query, texts):
    if not semantic_available():
        return None

    if not texts:
        return []

    model = os.environ["GEMINI_EMBEDDING_MODEL"]
    query_vector = embed_text(query, model)

    return [
        cosine_similarity(
            query_vector,
            embed_text(text, model)
        )
        for text in texts
    ]
