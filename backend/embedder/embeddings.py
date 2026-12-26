
import os
from dotenv import load_dotenv

from langchain_openai import OpenAIEmbeddings
from langchain_community.vectorstores import FAISS
from langchain_core.documents import Document

load_dotenv()

embeddings_model = OpenAIEmbeddings(
    model="text-embedding-3-small", api_key=os.getenv("OPENAI_API_KEY")
)


def create_vector_store(chunks):

    documents = [
        Document(
            page_content=chunk,
            metadata={"chunk_id": i}
        )
        for i, chunk in enumerate(chunks)
    ]

    vector_store = FAISS.from_documents(
        documents=documents,
        embedding=embeddings_model
    )

    os.makedirs("vector_store", exist_ok=True)

    vector_store.save_local("vector_store/youtube_index")

    print("Vector store created and saved successfully!")

    return vector_store


if __name__ == "__main__":

    chunks = [
        "Artificial Intelligence enables machines to perform intelligent tasks.",
        "Machine Learning is a subset of Artificial Intelligence.",
        "Python is a popular programming language."
    ]

    create_vector_store(chunks)
