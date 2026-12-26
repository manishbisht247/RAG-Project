
import os
from langchain_community.vectorstores import FAISS
from backend.embedder.embeddings import embeddings_model, generate_embeddings
from backend.text_splitter.splitter import split_transcript


def create_vector_store(chunks, vectors):

    texts = [chunk.page_content for chunk in chunks]
    metadatas = [chunk.metadata for chunk in chunks]

    vector_store = FAISS(
        embedding_function=embeddings_model,
        index=None,
        docstore=None,
        index_to_docstore_id=None
    )

    # Store pre-generated embeddings with their documents
    vector_store = FAISS.from_embeddings(
        text_embeddings=list(zip(texts, vectors)),
        embedding=embeddings_model,
        metadatas=metadatas
    )

    os.makedirs("vector_store", exist_ok=True)

    vector_store.save_local("vector_store/youtube_index")

    return vector_store

if __name__ == "__main__":


    video_id = "9doUKaJ1ytE"
    chunks = split_transcript(video_id)
    vectors = generate_embeddings(chunks)
    create_vector_store(chunks = chunks, vectors = vectors)