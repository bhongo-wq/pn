import os
import httpx


async def get_public_track(track_id: str) -> dict:
    client_id = os.getenv("SOUNDCLOUD_CLIENT_ID")
    if not client_id:
        return {
            "id": track_id,
            "title": "Sample SoundCloud Track",
            "playback_count": 4321,
        }
    # SoundCloud allows resolving by /tracks/{id} with client_id
    url = f"https://api.soundcloud.com/tracks/{track_id}"
    async with httpx.AsyncClient() as client:
        r = await client.get(url, params={"client_id": client_id})
        r.raise_for_status()
        data = r.json()
        return {
            "id": data.get("id"),
            "title": data.get("title"),
            "playback_count": data.get("playback_count"),
        }
