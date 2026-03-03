from typing import Iterable

import spacy


try:
    NLP = spacy.load("en_core_web_sm")
except OSError:
    NLP = spacy.blank("en")

# You can extend this dictionary based on your hiring domain.
SKILL_DICTIONARY = {
    "python",
    "java",
    "c++",
    "javascript",
    "typescript",
    "sql",
    "mysql",
    "postgresql",
    "mongodb",
    "fastapi",
    "flask",
    "django",
    "react",
    "node.js",
    "docker",
    "kubernetes",
    "aws",
    "azure",
    "gcp",
    "machine learning",
    "deep learning",
    "nlp",
    "pandas",
    "numpy",
    "scikit-learn",
    "spacy",
    "tensorflow",
    "pytorch",
    "git",
    "linux",
    "rest api",
    "html",
    "css",
}


def extract_skills_with_dictionary(text: str, skill_dictionary: Iterable[str]) -> set[str]:
    lowered = text.lower()
    found = {skill for skill in skill_dictionary if skill in lowered}
    return found


def extract_skills_with_ner(text: str) -> set[str]:
    doc = NLP(text)
    # Default spaCy model does not include SKILL labels, so we capture entities
    # likely to represent tools/technologies and intersect later.
    candidate_entities = {
        ent.text.lower().strip()
        for ent in doc.ents
        if ent.label_ in {"ORG", "PRODUCT", "WORK_OF_ART"}
    }
    return candidate_entities


def extract_skills(text: str) -> list[str]:
    dict_skills = extract_skills_with_dictionary(text, SKILL_DICTIONARY)
    ner_skills = extract_skills_with_ner(text)
    combined = sorted(dict_skills.union(ner_skills.intersection(SKILL_DICTIONARY)))
    return combined
