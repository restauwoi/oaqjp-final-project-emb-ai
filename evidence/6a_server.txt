"""Serve the emotion detection web app and connect it to Watson NLP."""

import os

from flask import Flask, render_template, request

from EmotionDetection import EmotionServiceError, emotion_detector

app = Flask(__name__)


@app.get("/")
def index():
    """Render the page for entering text and viewing a prediction."""
    return render_template("index.html", demo_mode=app.config.get("DEMO_MODE", False))


@app.get("/emotionDetector")
def detect_emotion():
    """Analyze text and return the result or an appropriate HTTP error."""
    text_to_analyze = request.args.get("textToAnalyze", "")

    try:
        result = emotion_detector(text_to_analyze)
    except EmotionServiceError:
        return "Watson NLP is unavailable. Please try again later.", 502

    dominant = result["dominant_emotion"]
    if dominant is None:
        return "Invalid text! Please try again!", 400

    scores = ", ".join(
        f"{name}: {score:.4f}"
        for name, score in result.items()
        if name != "dominant_emotion"
    )
    return f"Emotion scores: {scores}. Dominant emotion: {dominant}."


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
