
from pathlib import Path

from langchain_community.vectorstores import FAISS
from backend.transcript.extractor import extract_video_id

PROJECT_ROOT = Path(__file__).resolve().parents[2]
DEFAULT_INDEX_PATH = PROJECT_ROOT / "vector_store" / "youtube_index"
VIDEO_INDEX_ROOT = PROJECT_ROOT / "vector_store" / "videos"


def _get_embeddings_model():
    from backend.embedder.embeddings import embeddings_model

    return embeddings_model


def video_index_path(video_id: str) -> Path:
    validated_video_id = extract_video_id(video_id)
    return VIDEO_INDEX_ROOT / validated_video_id


def has_saved_vector_store(path: str | Path) -> bool:
    index_path = Path(path)
    return (index_path / "index.faiss").is_file() and (
        index_path / "index.pkl"
    ).is_file()


def create_vector_store(chunks, vectors, path: str | Path = DEFAULT_INDEX_PATH):

    texts = [chunk.page_content for chunk in chunks]
    metadatas = [chunk.metadata for chunk in chunks]

    vector_store = FAISS.from_embeddings(
        text_embeddings=list(zip(texts, vectors)),
        embedding=_get_embeddings_model(),
        metadatas=metadatas
    )

    index_path = Path(path)
    index_path.mkdir(parents=True, exist_ok=True)
    vector_store.save_local(str(index_path))

    return vector_store


def load_vector_store(path: str | Path = DEFAULT_INDEX_PATH):
    return FAISS.load_local(
        str(path),
        _get_embeddings_model(),
        allow_dangerous_deserialization=True
    )


if __name__ == "__main__":
    from backend.embedder.embeddings import generate_embeddings
    from backend.text_splitter.splitter import split_transcript

    video_id = "9doUKaJ1ytE"
    chunks = split_transcript(video_id)
    vectors = generate_embeddings(chunks)
    create_vector_store(
        chunks=chunks,
        vectors=vectors,
        path=video_index_path(video_id),
    )