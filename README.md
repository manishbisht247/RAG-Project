# YouTube AI Assistant

An AI-powered Chrome extension that summarizes YouTube videos
and allows users to ask questions about video content using RAG.

## Tech Stack

- Python
- FastAPI
- JavaScript
- Sentence Transformers
- FAISS
- LLM API

## Project Status

Currently in development.

## Configure Groq

1. Create an API key in the [Groq Console](https://console.groq.com/keys).
2. Add your key and model to the project-root `.env` file:
   ```env
   GROQ_API_KEY=your-groq-api-key
   GROQ_MODEL=openai/gpt-oss-20b
   ```
3. Keep `.env` private and never commit it.
4. Confirm that the model in `GROQ_MODEL` is available on your Groq plan.
5. Install dependencies with `pip install -r requirements.txt`.

`answer_question` accepts either an 11-character YouTube video ID or a video
URL, including standard watch, shortened, Shorts, embed, and live links.

Video indexes are saved locally under `vector_store/videos/<video_id>` and
reused after backend restarts. The first request for a video after this change
builds its per-video index; generated indexes are ignored by Git.

## Run the FastAPI backend

From the project root, start the API with:

```powershell
.\vRag\Scripts\python.exe -m uvicorn backend.main:app --reload
```

Open `http://127.0.0.1:8000/` to use the chat webpage, or
`http://127.0.0.1:8000/docs` to explore the API. The page sends a `POST`
request to `/api/chat` with a YouTube URL and question:

```json
{
  "video_url": "https://www.youtube.com/watch?v=dQw4w9WgXcQ",
  "question": "What is this video about?"
}
```

Set `CORS_ORIGINS` in `.env` to a comma-separated list of frontend origins
allowed to call the API, such as your Chrome extension's origin. CORS does not
authenticate callers; add authentication and rate limiting before exposing the
API publicly.