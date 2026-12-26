import sys
import types
import unittest
from unittest.mock import patch

from fastapi.testclient import TestClient

from backend.main import app


class ApiTests(unittest.TestCase):
    def setUp(self):
        self.client = TestClient(app)

    def test_health_endpoint(self):
        response = self.client.get("/health")

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json(), {"status": "healthy"})

    def test_home_serves_chat_page(self):
        response = self.client.get("/")

        self.assertEqual(response.status_code, 200)
        self.assertIn("text/html", response.headers["content-type"])
        self.assertIn("VideoMind", response.text)

    def test_frontend_assets_are_served(self):
        response = self.client.get("/static/app.js")

        self.assertEqual(response.status_code, 200)
        self.assertIn("api/chat", response.text)

    def test_chat_route_is_in_openapi_schema(self):
        self.assertIn("/api/chat", app.openapi()["paths"])

    def test_chat_returns_answer_for_youtube_url(self):
        qa_module = types.ModuleType("backend.rag.qa_chain")
        qa_module.answer_question = lambda video_id, question: (
            f"Answer for {video_id}: {question}"
        )

        with patch.dict(sys.modules, {"backend.rag.qa_chain": qa_module}):
            response = self.client.post(
                "/api/chat",
                json={
                    "video_url": "https://youtu.be/dQw4w9WgXcQ",
                    "question": "What happens?",
                },
            )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(
            response.json(),
            {
                "video_id": "dQw4w9WgXcQ",
                "answer": "Answer for dQw4w9WgXcQ: What happens?",
            },
        )

    def test_chat_rejects_invalid_youtube_url(self):
        response = self.client.post(
            "/api/chat",
            json={
                "video_url": "https://example.com/video",
                "question": "What happens?",
            },
        )

        self.assertEqual(response.status_code, 422)

    def test_chat_rejects_blank_question(self):
        response = self.client.post(
            "/api/chat",
            json={
                "video_url": "https://youtu.be/dQw4w9WgXcQ",
                "question": "   ",
            },
        )

        self.assertEqual(response.status_code, 422)


if __name__ == "__main__":
    unittest.main()
