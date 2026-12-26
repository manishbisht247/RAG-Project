import unittest

from backend.transcript.extractor import extract_video_id


class ExtractVideoIdTests(unittest.TestCase):
    def test_accepts_raw_video_id(self):
        self.assertEqual(extract_video_id("dQw4w9WgXcQ"), "dQw4w9WgXcQ")

    def test_extracts_supported_youtube_url_formats(self):
        cases = (
            "https://www.youtube.com/watch?v=dQw4w9WgXcQ&t=12",
            "https://youtu.be/dQw4w9WgXcQ?si=example",
            "https://m.youtube.com/shorts/dQw4w9WgXcQ",
            "https://www.youtube.com/embed/dQw4w9WgXcQ",
            "https://youtube.com/live/dQw4w9WgXcQ",
            "www.youtube.com/watch?v=dQw4w9WgXcQ",
        )

        for value in cases:
            with self.subTest(value=value):
                self.assertEqual(extract_video_id(value), "dQw4w9WgXcQ")

    def test_rejects_invalid_or_non_youtube_links(self):
        cases = (
            "",
            "not-a-video-id",
            "https://youtube.com.evil.example/watch?v=dQw4w9WgXcQ",
            "https://youtu.be/not-valid",
        )

        for value in cases:
            with self.subTest(value=value):
                with self.assertRaises(ValueError):
                    extract_video_id(value)


if __name__ == "__main__":
    unittest.main()
