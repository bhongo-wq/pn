from fastapi import FastAPI, HTTPException
from app.connectors import youtube, spotify, apple, soundcloud
from app import auth
from app.db import init_db

app = FastAPI(title="Zimbabwe Music Analytics API")


@app.on_event("startup")
def on_startup():
    init_db()


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/connectors/{platform}/public")
async def get_public(platform: str, id: str):
    platform = platform.lower()
    if platform == "youtube":
        data = await youtube.get_public_track(id)
    elif platform == "spotify":
        data = await spotify.get_public_track(id)
    elif platform == "apple":
        data = await apple.get_public_track(id)
    elif platform == "soundcloud":
        data = await soundcloud.get_public_track(id)
    else:
        raise HTTPException(status_code=404, detail="platform not found")
    return {"platform": platform, "data": data}


app.include_router(auth.router)
