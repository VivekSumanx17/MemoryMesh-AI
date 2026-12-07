import re

STOP_WORDS = {
    "what", "is", "the", "a", "an", "of",
    "for", "in", "to", "and", "was", "are",
    "tell", "me", "about", "which", "does"
}

SYNONYMS = {
    "release": "version",
    "revision": "version",
    "environment": "context",
    "live": "production",
    "machine": "server",
    "host": "server",
    "upgraded": "migrated",
    "upgrade": "migrated",
}


def tokenize(text):
    return [
        token for token in
        re.findall(r"\w+(?:\.\w+)*", str(text).casefold())
        if token not in STOP_WORDS
    ]


def normalize_tokens(text):
    return {
        SYNONYMS.get(token, token)
        for token in tokenize(text)
    }


def keyword_score(query, text):
    query_tokens = set(tokenize(query))
    text_tokens = set(tokenize(text))

    if not query_tokens:
        return 0.0

    return len(query_tokens & text_tokens) / len(query_tokens)


def lexical_score(query, text):
    query_tokens = normalize_tokens(query)
    text_tokens = normalize_tokens(text)

    if not query_tokens:
        return 0.0

    return len(query_tokens & text_tokens) / len(query_tokens)


def rank_score(relevance, confidence, status):
    confidence = max(0.0, min(1.0, confidence or 0.0))
    status_score = 1.0 if status == "active" else 0.7

    return round(
        0.75 * relevance
        + 0.20 * confidence
        + 0.05 * status_score,
        4
    )
