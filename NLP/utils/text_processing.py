import re

import spacy


try:
    NLP = spacy.load("en_core_web_sm")
except OSError:
    NLP = spacy.blank("en")


def normalize_whitespace(text: str) -> str:
    cleaned = re.sub(r"\s+", " ", text)
    return cleaned.strip()


def preprocess_text(text: str) -> str:
    normalized = normalize_whitespace(text.lower())
    doc = NLP(normalized)
    tokens = [
        token.lemma_
        for token in doc
        if not token.is_stop and not token.is_punct and not token.like_num
    ]
    return " ".join(tokens)
