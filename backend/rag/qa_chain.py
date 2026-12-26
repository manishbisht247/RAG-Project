
import sys
import threading
from pathlib import Path

PROJECT_ROOT = Path(__file__).resolve().parents[2]
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from backend.text_splitter.splitter import split_transcript
from backend.embedder.embeddings import generate_embeddings
from backend.vector_store.faiss_store import (
    create_vector_store,
    has_saved_vector_store,
    load_vector_store,
    video_index_path,
)
from backend.retriever.sementic_search import create_retriever
from backend.llm.groq import get_llm
from backend.transcript.extractor import extract_video_id

_vector_store_cache = {}
_vector_store_locks = {}
_cache_lock = threading.Lock()


def _get_video_vector_store(video_id):
    with _cache_lock:
        cached_store = _vector_store_cache.get(video_id)
        if cached_store is not None:
            return cached_store
        video_lock = _vector_store_locks.setdefault(video_id, threading.Lock())

    with video_lock:
        with _cache_lock:
            cached_store = _vector_store_cache.get(video_id)
            if cached_store is not None:
                return cached_store

        index_path = video_index_path(video_id)
        if has_saved_vector_store(index_path):
            vector_store = load_vector_store(index_path)
        else:
            chunks = split_transcript(video_id)
            vectors = generate_embeddings(chunks)
            vector_store = create_vector_store(chunks, vectors, path=index_path)

        with _cache_lock:
            _vector_store_cache[video_id] = vector_store
        return vector_store

def answer_question(video_url_or_id, question):
    video_id = extract_video_id(video_url_or_id)
    if not isinstance(question, str) or not question.strip():
        raise ValueError("A question is required.")
    question = question.strip()

    vector_store = _get_video_vector_store(video_id)
    retriever = create_retriever(vector_store, search_type="mmr", k=7)
    documents = retriever.invoke(question)

    if not documents:
        return "I could not find relevant information in the transcript."

    context = "\n\n".join(
        f"[Source {index}] {doc.page_content}"
        for index, doc in enumerate(documents, start=1)
    )

    prompt = f"""
    You are a helpful assistant answering questions about a YouTube video.
    Answer using ONLY the transcript context below; do not add outside knowledge.
    Start with a direct answer, then explain the relevant details from the transcript.
    For open-ended questions, give a useful, well-developed answer of about 3-6
    sentences or a short set of bullets. For a question asking for one specific
    fact, keep the answer focused but include any relevant context or qualification
    stated in the transcript. Do not add filler or repeat the same point.
    Cite relevant transcript timestamps (for example, [12.5s]) next to the claims
    they support. If the context does not contain the answer, say so clearly. 
    Also don't discuss anything about that i gave any transcripts in the prompt.

    if you dont get relevant information from the context, say "I could not find relevant information in the transcript."

    Context:
    {context}

    Question:
    {question}
    """

    response = get_llm().invoke(prompt)
    if isinstance(response.content, str):
        return response.content
    return "".join(
        block.get("text", "")
        for block in response.content
        if isinstance(block, dict) and block.get("type") == "text"
    )


if __name__ == "__main__":

    video_id = "https://www.youtube.com/watch?v=ldDJURJ87XI"
    question = "explain me the personal thoughts of person in podcast about his life"

    print(answer_question(video_id, question))
