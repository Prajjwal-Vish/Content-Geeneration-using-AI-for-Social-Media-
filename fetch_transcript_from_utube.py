# def extract_video_id(url):
#     # Regex to pull the ID from various YouTube URL formats
#     pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
#     match = re.search(pattern, url)
#     return match.group(1) if match else None

# def get_transcript(video_url, languages=('en','hi','es','fr','de')):
#     """
#     Fetch transcript from a YouTube video.
#     Args:
#         video_url: The YouTube video URL
#         languages: Tuple of language codes to fetch. Examples:
#                    - ('en',) - English only (default)
#                    - ('es',) - Spanish only
#                    - ('fr',) - French only
#                    - ('en', 'es') - Try English first, then Spanish if not available
#                    - ('de', 'en', 'fr') - Try German, then English, then French
#     Common language codes: en, es, fr, de, it, pt, ja, ko, zh-Hans, zh-Hant, ru, ar, hi
#     """
#     video_id = extract_video_id(video_url)
#     if not video_id:
#         return "Invalid YouTube URL"
#     try:
#         # Create an instance and fetch the transcript
#         api = YouTubeTranscriptApi()
#         transcript = api.fetch(video_id, languages=languages)

#         # Combine all parts into one clean block of text
#         full_text = " ".join([item.text for item in transcript])
#         return full_text
#     except Exception as e:
#         return f"Error: {str(e)}"

# # --- TEST IT HERE ---

# test_url = r"https://youtu.be/ebXXxoZ_DoE?si=wTKd2PuP19RD7wdf" # Replace with any video
# print("Fetching transcript...")
# print("-" * 30)
# print(get_transcript(test_url))



from youtube_transcript_api import YouTubeTranscriptApi
import re


def extract_video_id(url):
    # Regex to pull the ID from various YouTube URL formats
    pattern = r'(?:v=|\/)([0-9A-Za-z_-]{11}).*'
    match = re.search(pattern, url)
    return match.group(1) if match else None

def fetch_transcript_in_windows(video_url, window_minutes=15, languages=('en','hi')):
    """
    Fetch transcript once, then split into consecutive windows of `window_minutes`.
    Returns list_of_parts (each a string) and combined_full_text.
    """
    video_id = extract_video_id(video_url)
    if not video_id:
        raise ValueError("Invalid YouTube URL")

    api = getattr(fetch_transcript_in_windows, "api_instance", YouTubeTranscriptApi())
    try:
        segments = api.fetch(video_id, languages=languages)
    except Exception as e:
        raise

    segments = list(segments)
    if not segments:
        return [], ""

    def _get_start(s):
        if hasattr(s, 'start'):
            try:
                return float(getattr(s, 'start') or 0)
            except Exception:
                return 0.0
        try:
            return float(s.get('start', 0))
        except Exception:
            return 0.0

    def _get_text(s):
        if hasattr(s, 'text'):
            return getattr(s, 'text') or ""
        try:
            return s.get('text', '')
        except Exception:
            return ""

    max_start = max(_get_start(seg) for seg in segments)
    window_seconds = window_minutes * 60

    parts = []
    start = 0.0
    while start <= max_start:
        end = start + window_seconds
        window_texts = [_get_text(seg) for seg in segments if _get_start(seg) >= start and _get_start(seg) < end]
        parts.append(" ".join(t for t in window_texts if t).strip())
        start = end

    full_text = " ".join(p for p in parts if p)
    return parts, full_text

if __name__ == "__main__":
    url = r"https://youtu.be/ebXXxoZ_DoE?si=wTKd2PuP19RD7wdf"
    parts, full = fetch_transcript_in_windows(url, window_minutes=15)
    # for i, p in enumerate(parts, 1):
    #     if p:
    #         with open(f"transcript_part_{i}.txt", "w", encoding="utf-8") as f:
    #             f.write(p)
    # combined file
    
    with open("transcript_full.txt", "w", encoding="utf-8") as f:
        f.write(full)