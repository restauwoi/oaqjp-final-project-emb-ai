"""Detect text emotions with the IBM Watson NLP EmotionPredict service."""

import os

import requests

WATSON_URL = (
    "https://sn-watson-emotion.labs.skills.network/"
    "v1/watson.runtime.nlp.v1/NlpService/EmotionPredict"
)
MODEL_HEADERS = {
    "grpc-metadata-mm-model-id": "emotion_aggregated-workflow_lang_en_stock"
}
EMOTIONS = ("anger", "disgust", "fear", "joy", "sadness")


class EmotionServiceError(RuntimeError):
    """Watson NLP could not return a usable prediction."""


def emotion_detector(text_to_analyze):
    """Return five Watson emotion scores and the highest-scoring emotion."""
    invalid = dict.fromkeys((*EMOTIONS, "dominant_emotion"))
    if not isinstance(text_to_analyze, str) or not text_to_analyze.strip():
        return invalid

    try:
        response = requests.post(
            os.environ.get("WATSON_EMOTION_URL", WATSON_URL),
            json={"raw_document": {"text": text_to_analyze}},
            headers=MODEL_HEADERS,
            timeout=10,
        )
        if response.status_code == 400:
            return invalid
        response.raise_for_status()

        raw_scores = response.json()["emotionPredictions"][0]["emotion"]
        scores = {emotion: float(raw_scores[emotion]) for emotion in EMOTIONS}
        if any(not 0 <= score <= 1 for score in scores.values()):
            raise ValueError("Watson returned an invalid emotion score.")
    except (requests.RequestException, KeyError, IndexError, TypeError, ValueError) as error:
        raise EmotionServiceError("Watson NLP could not analyze the text.") from error

    return {**scores, "dominant_emotion": max(scores, key=scores.get)}
