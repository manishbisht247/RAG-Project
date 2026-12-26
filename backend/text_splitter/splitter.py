from langchain_text_splitters import RecursiveCharacterTextSplitter
from backend.transcript.extractor import transcript


def split_transcript(video_id):
    splitter = RecursiveCharacterTextSplitter(chunk_size = 1000, chunk_overlap = 150)

    transcript_text = transcript(video_id)
    chunks = splitter.create_documents([transcript_text])
    return chunks

