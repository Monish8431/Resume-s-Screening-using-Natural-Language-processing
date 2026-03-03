from typing import Sequence

import numpy as np
from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.linear_model import LogisticRegression
from sklearn.metrics.pairwise import cosine_similarity


def rank_resumes(job_description: str, processed_resumes: Sequence[str]) -> list[float]:
    corpus = [job_description] + list(processed_resumes)
    vectorizer = TfidfVectorizer(ngram_range=(1, 2))
    tfidf_matrix = vectorizer.fit_transform(corpus)
    jd_vector = tfidf_matrix[0:1]
    resume_vectors = tfidf_matrix[1:]
    similarities = cosine_similarity(resume_vectors, jd_vector).flatten()
    return similarities.tolist()


def scores_to_percentages(scores: Sequence[float]) -> list[float]:
    return [round(score * 100.0, 2) for score in scores]


def train_fit_classifier(
    historical_texts: Sequence[str],
    historical_labels: Sequence[int],
):
    if len(historical_texts) < 8 or len(set(historical_labels)) < 2:
        return None, None

    vectorizer = TfidfVectorizer(ngram_range=(1, 2), max_features=2500)
    x_train = vectorizer.fit_transform(historical_texts)
    model = LogisticRegression(max_iter=1000)
    model.fit(x_train, historical_labels)
    return vectorizer, model


def predict_fit_probability(
    model,
    vectorizer,
    processed_resumes: Sequence[str],
    fallback_scores: Sequence[float],
) -> list[float]:
    if model is None or vectorizer is None:
        return [round(score * 100.0, 2) for score in fallback_scores]

    x_test = vectorizer.transform(processed_resumes)
    probabilities = model.predict_proba(x_test)[:, 1]
    return [round(float(p) * 100.0, 2) for p in probabilities]


def create_training_labels(percentages: Sequence[float]) -> list[int]:
    if not percentages:
        return []
    threshold = float(np.median(percentages))
    return [1 if p >= threshold else 0 for p in percentages]
