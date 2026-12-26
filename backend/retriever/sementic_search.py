from langchain_community.vectorstores import FAISS
from backend.embedder.embeddings import embeddings_model


def load_vector_store(path="vector_store/youtube_index"):

    vector_store = FAISS.load_local(
        path,
        embeddings_model,
        allow_dangerous_deserialization=True
    )

    return vector_store

def create_retriever(vector_store, search_type="mmr", k=6):

    retriever = vector_store.as_retriever(
        search_type=search_type,
        search_kwargs={
            "k": k,
            "fetch_k": max(k * 3, 20),
            "lambda_mult": 0.6,
        } if search_type == "mmr" else {"k": k}
    )

    return retriever


if __name__ == "__main__":

    db = load_vector_store()

    print("FAISS index loaded successfully!")
    print("Total vectors:", db.index.ntotal)

    retriever = create_retriever(db)

    query = "What is told about morals in this video?"

    results = retriever.invoke(query)

    for i, doc in enumerate(results):
        print(f"\nResult {i + 1}")
        print(doc.page_content)
        print("Metadata:", doc.metadata)