from fastapi import APIRouter, Request, Depends, HTTPException
from typing import Optional
from fastapi.responses import RedirectResponse
from urllib.parse import urlencode
import os
import time
import requests
from app.db import SessionLocal
from app import models
from app.crypto import encrypt

router = APIRouter(prefix="/auth")


def get_db():
    db = SessionLocal()
    try:
        yield db
    finally:
        db.close()


@router.get("/spotify/login")
def spotify_login():
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    redirect = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8000/auth/spotify/callback")
    if not client_id:
        raise HTTPException(500, "SPOTIFY_CLIENT_ID not configured")
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect,
        "scope": "user-read-email user-read-private user-top-read",
    }
    url = f"https://accounts.spotify.com/authorize?{urlencode(params)}"
    return RedirectResponse(url)


@router.get("/spotify/callback", name="spotify_callback", response_model=None)
def spotify_callback(code: Optional[str] = None, db=Depends(get_db)):
    if not code:
        raise HTTPException(400, "missing code")
    client_id = os.getenv("SPOTIFY_CLIENT_ID")
    client_secret = os.getenv("SPOTIFY_CLIENT_SECRET")
    redirect = os.getenv("SPOTIFY_REDIRECT_URI", "http://localhost:8000/auth/spotify/callback")
    token_url = "https://accounts.spotify.com/api/token"
    data = {
        "grant_type": "authorization_code",
        "code": code,
        "redirect_uri": redirect,
    }
    r = requests.post(token_url, data=data, auth=(client_id, client_secret))
    r.raise_for_status()
    tok = r.json()
    # store encrypted
    access = encrypt(tok.get("access_token"))
    refresh = encrypt(tok.get("refresh_token")) if tok.get("refresh_token") else None
    db_tok = models.OAuthToken(platform="spotify", access_token=access, refresh_token=refresh, scope=tok.get("scope"), expires_at=int(time.time()) + tok.get("expires_in", 0))
    db.add(db_tok)
    db.commit()
    return {"status": "ok", "platform": "spotify"}


@router.get("/youtube/login")
def youtube_login():
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    redirect = os.getenv("YOUTUBE_REDIRECT_URI", "http://localhost:8000/auth/youtube/callback")
    if not client_id:
        raise HTTPException(500, "YOUTUBE_CLIENT_ID not configured")
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect,
        "scope": "https://www.googleapis.com/auth/youtube.readonly",
        "access_type": "offline",
        "include_granted_scopes": "true",
    }
    url = f"https://accounts.google.com/o/oauth2/v2/auth?{urlencode(params)}"
    return RedirectResponse(url)


@router.get("/youtube/callback", name="youtube_callback", response_model=None)
def youtube_callback(code: Optional[str] = None, db=Depends(get_db)):
    if not code:
        raise HTTPException(400, "missing code")
    client_id = os.getenv("YOUTUBE_CLIENT_ID")
    client_secret = os.getenv("YOUTUBE_CLIENT_SECRET")
    redirect = os.getenv("YOUTUBE_REDIRECT_URI", "http://localhost:8000/auth/youtube/callback")
    token_url = "https://oauth2.googleapis.com/token"
    data = {
        "code": code,
        "client_id": client_id,
        "client_secret": client_secret,
        "redirect_uri": redirect,
        "grant_type": "authorization_code",
    }
    r = requests.post(token_url, data=data)
    r.raise_for_status()
    tok = r.json()
    access = encrypt(tok.get("access_token"))
    refresh = encrypt(tok.get("refresh_token")) if tok.get("refresh_token") else None
    db_tok = models.OAuthToken(platform="youtube", access_token=access, refresh_token=refresh, scope=tok.get("scope"), expires_at=int(time.time()) + tok.get("expires_in", 0))
    db.add(db_tok)
    db.commit()
    return {"status": "ok", "platform": "youtube"}


@router.get("/soundcloud/login")
def soundcloud_login():
    client_id = os.getenv("SOUNDCLOUD_CLIENT_ID")
    redirect = os.getenv("SOUNDCLOUD_REDIRECT_URI", "http://localhost:8000/auth/soundcloud/callback")
    if not client_id:
        raise HTTPException(500, "SOUNDCLOUD_CLIENT_ID not configured")
    params = {
        "client_id": client_id,
        "response_type": "code",
        "redirect_uri": redirect,
        "scope": "non-expiring",
    }
    url = f"https://soundcloud.com/connect?{urlencode(params)}"
    return RedirectResponse(url)


@router.get("/soundcloud/callback", name="soundcloud_callback", response_model=None)
def soundcloud_callback(code: Optional[str] = None, db=Depends(get_db)):
    if not code:
        raise HTTPException(400, "missing code")
    client_id = os.getenv("SOUNDCLOUD_CLIENT_ID")
    client_secret = os.getenv("SOUNDCLOUD_CLIENT_SECRET")
    token_url = "https://api.soundcloud.com/oauth2/token"
    redirect = os.getenv("SOUNDCLOUD_REDIRECT_URI", "http://localhost:8000/auth/soundcloud/callback")
    data = {
        "client_id": client_id,
        "client_secret": client_secret,
        "grant_type": "authorization_code",
        "redirect_uri": redirect,
        "code": code,
    }
    r = requests.post(token_url, data=data)
    r.raise_for_status()
    tok = r.json()
    access = encrypt(tok.get("access_token"))
    refresh = encrypt(tok.get("refresh_token")) if tok.get("refresh_token") else None
    db_tok = models.OAuthToken(platform="soundcloud", access_token=access, refresh_token=refresh, scope=tok.get("scope"), expires_at=int(time.time()) + tok.get("expires_in", 0) if tok.get("expires_in") else None)
    db.add(db_tok)
    db.commit()
    return {"status": "ok", "platform": "soundcloud"}


@router.post("/apple/developer-token")
def apple_store_dev_token(body: dict, db=Depends(get_db)):
    # Accept developer token and store as an OAuthToken-like record
    token = body.get("developer_token")
    if not token:
        raise HTTPException(400, "developer_token required")
    enc = encrypt(token)
    db_tok = models.OAuthToken(platform="apple", access_token=enc)
    db.add(db_tok)
    db.commit()
    return {"status": "ok"}
