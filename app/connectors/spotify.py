import os
import httpx


async def get_public_track(track_id: str) -> dict:
    # Use Spotify Web API if client credentials available, otherwise return sample
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    if not client_id or not client_secret:
        return {
            "id": track_id,
            "title": "Sample Spotify Track",
            "popularity": 55,
            "audio_features": {"tempo": 120.0, "danceability": 0.8},
        }

    # Get token via Client Credentials
    token_url = "https://accounts.spotify.com/api/token"
    async with httpx.AsyncClient() as client:
        r = await client.post(token_url, data={"grant_type": "client_credentials"}, auth=(client_id, client_secret))
        r.raise_for_status()
        tok = r.json()
        access = tok["access_token"]
        headers = {"Authorization": f"Bearer {access}"}
        track = await client.get(f"https://api.spotify.com/v1/tracks/{track_id}", headers=headers)
        track.raise_for_status()
        data = track.json()
        # fetch audio features
        af = await client.get(f"https://api.spotify.com/v1/audio-features/{track_id}", headers=headers)
        af.raise_for_status()
        features = af.json()
        return {
            "id": data.get("id"),
            "title": data.get("name"),
            "popularity": data.get("popularity"),
            "audio_features": features,
        }
