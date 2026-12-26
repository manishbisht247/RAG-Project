from youtube_transcript_api import YouTubeTranscriptApi, TranscriptDisabled
import sys

def transcript(video_id):
    api = YouTubeTranscriptApi()

    transcripts = api.list(video_id)

    try:
        t = transcripts.find_transcript(['en', 'hi'])

    except Exception:
        t = next(iter(transcripts))
    
    except TranscriptDisabled:
        print("Transcript is disabled for this video.")
        sys.exit(1)

    text = " ".join(s.text for s in t.fetch())
    return text
