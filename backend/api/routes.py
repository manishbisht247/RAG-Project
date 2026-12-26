from fastapi import APIRouter, HTTPException
from pydantic import BaseModel, Field, field_validator

from backend.transcript.extractor import extract_video_id

router = APIRouter()


class ChatRequest(BaseModel):
    video_url: str = Field(
        min_length=1,
        max_length=2048,
        description="YouTube video URL or 11-character video ID.",
    )
    question: str = Field(min_length=1, max_length=4000)

    @field_validator("video_url", "question", mode="before")
    @classmethod
    def trim_text(cls, value: object) -> object:
        return value.strip() if isinstance(value, str) else value


class ChatResponse(BaseModel):
    video_id: str
    answer: str


@router.post("/chat", response_model=ChatResponse)
def chat(request: ChatRequest) -> ChatResponse:
    try:
        video_id = extract_video_id(request.video_url)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc

    try:
        from backend.rag.qa_chain import answer_question

        answer = answer_question(video_id, request.question)
    except ValueError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except RuntimeError as exc:
        raise HTTPException(status_code=503, detail=str(exc)) from exc

    return ChatResponse(video_id=video_id, answer=answer)