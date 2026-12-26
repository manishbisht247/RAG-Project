import tempfile
import unittest
from pathlib import Path
from unittest.mock import patch

from langchain_core.documents import Document
from langchain_core.embeddings import Embeddings

from backend.vector_store.faiss_store import (
    create_vector_store,
    has_saved_vector_store,
    load_vector_store,
    video_index_path,
)


class TinyEmbeddings(Embeddings):
    def embed_documents(self, texts: list[str]) -> list[list[float]]:
        return [[1.0, 0.0] for _ in texts]

    def embed_query(self, text: str) -> list[float]:
        return [1.0, 0.0]


class VectorStorePersistenceTests(unittest.TestCase):
    def test_each_video_uses_a_separate_index_directory(self):
        first = video_index_path("dQw4w9WgXcQ")
        second = video_index_path("9bZkp7q19f0")

        self.assertNotEqual(first, second)
        self.assertEqual(first.parent, second.parent)

    def test_saved_index_can_be_loaded_again(self):
        documents = [
            Document(
                page_content="The video transcript content.",
                metadata={"video_id": "dQw4w9WgXcQ"},
            )
        ]

        with tempfile.TemporaryDirectory() as directory:
            index_path = Path(directory) / "video-index"
            with patch(
                "backend.vector_store.faiss_store._get_embeddings_model",
                return_value=TinyEmbeddings(),
            ):
                create_vector_store(
                    documents,
                    [[1.0, 0.0]],
                    path=index_path,
                )
                self.assertTrue(has_saved_vector_store(index_path))
                loaded_store = load_vector_store(index_path)

            results = loaded_store.similarity_search("transcript", k=1)

        self.assertEqual(results[0].page_content, documents[0].page_content)


if __name__ == "__main__":
    unittest.main()
