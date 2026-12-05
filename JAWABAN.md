# Jawaban Proyek Akhir Detektor Emosi

Salin isi blok sesuai aktivitas di Skills Network. Untuk 6b dan 7c, unggah file PNG dengan nama yang tercantum.

Pengujian deteksi lokal memakai respons simulasi karena endpoint Watson kursus tidak dapat dijangkau dari lingkungan ini. Aplikasi menggunakan Watson NLP sebagai backend bawaan. Tangkapan layar adalah hasil menjalankan antarmuka Flask lokal.

## Tugas 1. URL README.md

```text
https://github.com/restauwoi/emotion-detector/blob/main/README.md
```

## Tugas 2a. Fungsi deteksi emosi

```python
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
```

## Tugas 2b. Keluaran terminal impor dan pengujian

```text
$ python -c 'from unittest.mock import patch; from test_emotion_detection import watson_fixture; from EmotionDetection.emotion_detection import emotion_detector; print('"'"'Watson: simulated response for this test'"'"'); test = patch('"'"'EmotionDetection.emotion_detection.requests.post'"'"', return_value=watson_fixture('"'"'joy'"'"')); test.start(); print('"'"'emotion_detector imported successfully'"'"'); print(emotion_detector('"'"'I think I am having fun'"'"')['"'"'dominant_emotion'"'"'])'
Watson: simulated response for this test
emotion_detector imported successfully
joy
```

## Tugas 3a. Format keluaran emotion_detector

```python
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
```

## Tugas 3b. Keluaran terminal format skor

```text
$ python -c 'from unittest.mock import patch; from test_emotion_detection import watson_fixture; import json; from EmotionDetection import emotion_detector; print('"'"'Watson: simulated response for this test'"'"'); test = patch('"'"'EmotionDetection.emotion_detection.requests.post'"'"', return_value=watson_fixture('"'"'anger'"'"')); test.start(); print(json.dumps(emotion_detector('"'"'I am really mad about this'"'"'), indent=2))'
Watson: simulated response for this test
{
  "anger": 0.8,
  "disgust": 0.05,
  "fear": 0.05,
  "joy": 0.05,
  "sadness": 0.05,
  "dominant_emotion": "anger"
}
```

## Tugas 4a. URL paket EmotionDetection

```text
https://github.com/restauwoi/emotion-detector/blob/main/EmotionDetection/__init__.py
```

## Tugas 4b. Keluaran terminal validasi paket

```text
$ python -c 'import EmotionDetection; from EmotionDetection import emotion_detector; assert hasattr(EmotionDetection, '"'"'__path__'"'"'); assert callable(emotion_detector); print('"'"'EmotionDetection package imported successfully.'"'"'); print('"'"'Exported callable:'"'"', emotion_detector.__name__)'
EmotionDetection package imported successfully.
Exported callable: emotion_detector
```

## Tugas 5a. Kode unit test

```python
"""Test score formatting, all five emotions, and Flask error responses."""

import unittest
from unittest.mock import Mock, patch

import requests

from EmotionDetection import EmotionServiceError, emotion_detector
from EmotionDetection.emotion_detection import EMOTIONS, MODEL_HEADERS, WATSON_URL
from server import app

SAMPLE_TEXTS = {
    "I think I am having fun": "joy",
    "I am really mad about this": "anger",
    "I feel disgusted just hearing about this": "disgust",
    "I am so sad about this": "sadness",
    "I am really afraid that this will happen": "fear",
}


def watson_fixture(dominant, status=200):
    """Build a simulated Watson response with one clearly dominant score."""
    scores = dict.fromkeys(EMOTIONS, 0.05)
    scores[dominant] = 0.80
    return Mock(
        status_code=status,
        **{"json.return_value": {"emotionPredictions": [{"emotion": scores}]}},
    )


class EmotionDetectionTests(unittest.TestCase):
    """Exercise the package and Flask routes without an external dependency."""

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_five_dominant_emotions(self, mock_post):
        """Format each Watson category and send its expected request."""
        for text, emotion in SAMPLE_TEXTS.items():
            with self.subTest(emotion=emotion):
                mock_post.return_value = watson_fixture(emotion)
                result = emotion_detector(text)
                self.assertEqual(result["dominant_emotion"], emotion)
                self.assertEqual(result[emotion], 0.80)
                self.assertEqual(set(result), {*EMOTIONS, "dominant_emotion"})
                mock_post.assert_called_with(
                    WATSON_URL,
                    headers=MODEL_HEADERS,
                    json={"raw_document": {"text": text}},
                    timeout=10,
                )

    @patch("EmotionDetection.emotion_detection.requests.post", return_value=Mock(status_code=400))
    def test_watson_bad_request_returns_empty_scores(self, _mock_post):
        """An HTTP 400 response produces the expected null-valued object."""
        self.assertEqual(
            emotion_detector("Invalid input"),
            dict.fromkeys((*EMOTIONS, "dominant_emotion")),
        )

    @patch("EmotionDetection.emotion_detection.requests.post")
    def test_blank_input_skips_watson(self, mock_post):
        """Blank text returns null values without calling Watson."""
        self.assertTrue(all(value is None for value in emotion_detector("  ").values()))
        mock_post.assert_not_called()

    @patch("EmotionDetection.emotion_detection.requests.post", side_effect=requests.Timeout)
    def test_watson_timeout_raises_service_error(self, _mock_post):
        """A timeout is reported separately from invalid input."""
        with self.assertRaises(EmotionServiceError):
            emotion_detector("I am happy")

    @patch("EmotionDetection.emotion_detection.requests.post", return_value=watson_fixture("joy"))
    def test_flask_returns_successful_prediction(self, _mock_post):
        """The Flask route displays the model scores and dominant emotion."""
        response = app.test_client().get("/emotionDetector", query_string={
            "textToAnalyze": "I think I am having fun",
        })
        self.assertEqual(response.status_code, 200)
        self.assertIn("Dominant emotion: joy.", response.get_data(as_text=True))

    def test_flask_rejects_empty_input(self):
        """The Flask route returns HTTP 400 and a readable error."""
        response = app.test_client().get("/emotionDetector?textToAnalyze=")
        self.assertEqual(response.status_code, 400)
        self.assertIn("Invalid text!", response.get_data(as_text=True))

    @patch("server.emotion_detector", side_effect=EmotionServiceError)
    def test_flask_reports_watson_unavailability(self, _mock_detector):
        """An unavailable backend is surfaced as HTTP 502."""
        response = app.test_client().get("/emotionDetector?textToAnalyze=Hello")
        self.assertEqual(response.status_code, 502)
        self.assertIn("Watson NLP is unavailable", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
```

## Tugas 5b. Keluaran terminal unit test

```text
$ python -m unittest -v test_emotion_detection
test_blank_input_skips_watson (test_emotion_detection.EmotionDetectionTests.test_blank_input_skips_watson)
Blank text returns null values without calling Watson. ... ok
test_five_dominant_emotions (test_emotion_detection.EmotionDetectionTests.test_five_dominant_emotions)
Format each Watson category and send its expected request. ... ok
test_flask_rejects_empty_input (test_emotion_detection.EmotionDetectionTests.test_flask_rejects_empty_input)
The Flask route returns HTTP 400 and a readable error. ... ok
test_flask_reports_watson_unavailability (test_emotion_detection.EmotionDetectionTests.test_flask_reports_watson_unavailability)
An unavailable backend is surfaced as HTTP 502. ... ok
test_flask_returns_successful_prediction (test_emotion_detection.EmotionDetectionTests.test_flask_returns_successful_prediction)
The Flask route displays the model scores and dominant emotion. ... ok
test_watson_bad_request_returns_empty_scores (test_emotion_detection.EmotionDetectionTests.test_watson_bad_request_returns_empty_scores)
An HTTP 400 response produces the expected null-valued object. ... ok
test_watson_timeout_raises_service_error (test_emotion_detection.EmotionDetectionTests.test_watson_timeout_raises_service_error)
A timeout is reported separately from invalid input. ... ok

----------------------------------------------------------------------
Ran 7 tests in 0.024s

OK
```

## Tugas 6a. Kode penyebaran Flask

```python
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
        return "Invalid text! Please try again.", 400

    scores = ", ".join(
        f"{name}: {score:.4f}"
        for name, score in result.items()
        if name != "dominant_emotion"
    )
    return f"Emotion scores: {scores}. Dominant emotion: {dominant}."


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
```

## Tugas 6b. Tangkapan layar penyebaran

Unggah [6b_deployment_test.png](evidence/6b_deployment_test.png). Hasil joy berasal dari respons Watson yang disimulasikan.

## Tugas 7a. Penanganan status 400 di emotion_detector

```python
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
```

## Tugas 7b. Penanganan input kosong pada rute Flask

```python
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
        return "Invalid text! Please try again.", 400

    scores = ", ".join(
        f"{name}: {score:.4f}"
        for name, score in result.items()
        if name != "dominant_emotion"
    )
    return f"Emotion scores: {scores}. Dominant emotion: {dominant}."
```

## Tugas 7c. Tangkapan layar penanganan kesalahan

Unggah [7c_error_handling_interface.png](evidence/7c_error_handling_interface.png). Flask mengembalikan HTTP 400 dan antarmuka menampilkan pesan kesalahan.

## Tugas 8a. Kode server.py yang dianalisis

```python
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
        return "Invalid text! Please try again.", 400

    scores = ", ".join(
        f"{name}: {score:.4f}"
        for name, score in result.items()
        if name != "dominant_emotion"
    )
    return f"Emotion scores: {scores}. Dominant emotion: {dominant}."


if __name__ == "__main__":
    app.run(host="127.0.0.1", port=int(os.environ.get("PORT", "5000")))
```

## Tugas 8b. Keluaran terminal Pylint

```text
$ python -m pylint server.py
--------------------------------------------------------------------
Your code has been rated at 10.00/10 (previous run: 10.00/10, +0.00)
```
