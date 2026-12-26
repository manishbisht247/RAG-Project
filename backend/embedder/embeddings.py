
from langchain_huggingface import HuggingFaceEmbeddings
from backend.text_splitter.splitter import split_transcript

# Initialize the embedding model
embeddings_model = HuggingFaceEmbeddings(
    model_name="sentence-transformers/all-MiniLM-L6-v2",
    model_kwargs={"device": "cpu"},
    encode_kwargs={"normalize_embeddings": True}
)


def generate_embeddings(chunks):

    texts = [
        chunk.page_content if hasattr(chunk, "page_content") else chunk
        for chunk in chunks
    ]

    embeddings = embeddings_model.embed_documents(texts)

    return embeddings


if __name__ == "__main__":
    video_id = "skwFMHoczdk"
    chunks = split_transcript(video_id)


    vectors = generate_embeddings(chunks)

    print("Total chunks:", len(chunks))
    print("Total embeddings:", len(vectors))
    print("Dimensions per embedding:", len(vectors[0]))
    print("First embedding:", vectors[0][:5])
