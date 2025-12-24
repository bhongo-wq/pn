import os
import httpx


async def get_public_track(track_id: str) -> dict:
    # Apple Music API requires a developer token; if absent return stub
    dev_token = os.getenv("APPLE_MUSIC_DEVELOPER_TOKEN")
    if not dev_token:
        return {
            "id": track_id,
            "title": "Sample Apple Music Track",
            "chart_rank": None,
        }
    headers = {"Authorization": f"Bearer {dev_token}"}
    async with httpx.AsyncClient() as client:
        r = await client.get(f"https://api.music.apple.com/v1/catalog/us/songs/{track_id}", headers=headers)
        r.raise_for_status()
        data = r.json()
        items = data.get("data", [])
        if not items:
            return {}
        item = items[0]
        return {"id": track_id, "title": item["attributes"].get("name")}
