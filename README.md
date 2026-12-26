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
2. Add the `GROQ_API_KEY` and `GROQ_MODEL` entries from `.env.example` to your project-root `.env` file. If `.env` does not exist, copy `.env.example` to create it.
3. Replace the `GROQ_API_KEY` placeholder with your key. Keep `.env` private and never commit it.
4. Confirm that the model in `GROQ_MODEL` is available on your Groq plan.
5. Install dependencies with `pip install -r requirements.txt`.

`answer_question` accepts either an 11-character YouTube video ID or a video
URL, including standard watch, shortened, Shorts, embed, and live links.