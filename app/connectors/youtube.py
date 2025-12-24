import os
import httpx


async def get_public_track(track_id: str) -> dict:
    api_key = os.getenv("YOUTUBE_API_KEY")
    if not api_key:
        return {
            "id": track_id,
            "title": "Sample YouTube Video",
            "viewCount": 12345,
            "likeCount": 678,
        }
    url = "https://www.googleapis.com/youtube/v3/videos"
    params = {"part": "snippet,statistics", "id": track_id, "key": api_key}
    async with httpx.AsyncClient() as client:
        r = await client.get(url, params=params)
        r.raise_for_status()
        items = r.json().get("items", [])
        if not items:
            return {}
        item = items[0]
        return {
            "id": track_id,
            "title": item["snippet"]["title"],
            "viewCount": item["statistics"].get("viewCount"),
            "likeCount": item["statistics"].get("likeCount"),
        }
