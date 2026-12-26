
import re
from urllib.parse import parse_qs, urlparse

from youtube_transcript_api import (
    RequestBlocked,
    TranscriptsDisabled,
    NoTranscriptFound,
    YouTubeTranscriptApi
)

_VIDEO_ID_PATTERN = re.compile(r"[A-Za-z0-9_-]{11}")
_YOUTUBE_HOSTS = {
    "youtube.com",
    "www.youtube.com",
    "m.youtube.com",
    "music.youtube.com",
    "youtube-nocookie.com",
    "www.youtube-nocookie.com",
}


def extract_video_id(video_url_or_id: str) -> str:
    if not isinstance(video_url_or_id, str) or not video_url_or_id.strip():
        raise ValueError("Provide a YouTube video URL or an 11-character video ID.")

    value = video_url_or_id.strip()
    if _VIDEO_ID_PATTERN.fullmatch(value):
        return value

    if value.startswith("//"):
        value = f"https:{value}"
    elif "://" not in value:
        value = f"https://{value}"

    parsed_url = urlparse(value)
    host = (parsed_url.hostname or "").lower()
    video_id = None

    if host == "youtu.be":
        video_id = parsed_url.path.strip("/").split("/", 1)[0]
    elif host in _YOUTUBE_HOSTS:
        if parsed_url.path.rstrip("/") == "/watch":
            video_id = parse_qs(parsed_url.query).get("v", [None])[0]
        else:
            path_parts = [part for part in parsed_url.path.split("/") if part]
            if len(path_parts) >= 2 and path_parts[0] in {
                "embed",
                "shorts",
                "live",
                "v",
            }:
                video_id = path_parts[1]

    if video_id and _VIDEO_ID_PATTERN.fullmatch(video_id):
        return video_id

    raise ValueError("Provide a valid YouTube video URL or an 11-character video ID.")


def transcript(video_id):
    api = YouTubeTranscriptApi()

    try:
        transcripts = api.list(video_id)
        try:
            selected = transcripts.find_transcript(["en", "en-US", "hi"])
        except (NoTranscriptFound, AttributeError):
            selected = next(iter(transcripts))
        return selected.fetch()
    except (TranscriptsDisabled, NoTranscriptFound):
        raise ValueError("A transcript is unavailable for this video.")
    except RequestBlocked as exc:
        raise RuntimeError("YouTube blocked the transcript request.") from exc


if __name__ == "__main__":

    video_id = "4d8dtl9FwMA"

    data = transcript(video_id)
    text = " ".join(t.text for t in data)
    print(text)