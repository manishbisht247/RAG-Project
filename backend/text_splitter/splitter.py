from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.transcript.extractor import transcript


def split_transcript(video_id):
    splitter = RecursiveCharacterTextSplitter(
        chunk_size=800,
        chunk_overlap=160,
        separators=["\n\n", "\n", ". ", "? ", "! ", " ", ""],
    )

    transcript_items = transcript(video_id)
    if not transcript_items:
        raise ValueError("No transcript was available for this video.")

    paragraphs = []
    for item in transcript_items:
        start = getattr(item, "start", None)
        text = getattr(item, "text", str(item)).replace("\n", " ").strip()
        if text:
            paragraphs.append(f"[{start:.1f}s] {text}" if start is not None else text)

    chunks = splitter.create_documents(
        [" ".join(paragraphs)],
        metadatas=[{"video_id": video_id}],
    )
    return chunks

if __name__== "__main__":
    
    text = split_transcript("skwFMHoczdk")

    print(text)