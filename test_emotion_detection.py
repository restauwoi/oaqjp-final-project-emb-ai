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
        self.assertEqual(response.get_data(as_text=True), "Invalid text! Please try again!")

    @patch("server.emotion_detector", side_effect=EmotionServiceError)
    def test_flask_reports_watson_unavailability(self, _mock_detector):
        """An unavailable backend is surfaced as HTTP 502."""
        response = app.test_client().get("/emotionDetector?textToAnalyze=Hello")
        self.assertEqual(response.status_code, 502)
        self.assertIn("Watson NLP is unavailable", response.get_data(as_text=True))


if __name__ == "__main__":
    unittest.main()
