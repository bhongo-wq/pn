 # Zimbabwe Music Analytics — Backend (FastAPI)

This repository contains the backend API (FastAPI) and connector logic for the Zimbabwe Music Analytics MVP. The backend ingests public and (optionally) private streaming analytics from major platforms and exposes simple REST endpoints for a frontend to request artist/track metrics.

Quick overview
- Language & framework: Python + FastAPI
- DB: SQLite (SQLAlchemy) for MVP; schema in `app/models.py`
- Token storage: encrypted with Fernet (`app/crypto.py`) and stored in `oauth_tokens` table
- Connectors: YouTube, Spotify, Apple Music (catalog), SoundCloud (public) in `app/connectors`
- OAuth onboarding endpoints in `app/auth.py` for Spotify, YouTube, SoundCloud; Apple accepts a developer token for API access

Getting started (local)

```bash
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --reload
```

Environment variables
Fill or copy `.env.example` to `.env` and set values. Important variables:

- `FERNET_KEY` — base64 Fernet key used to encrypt OAuth tokens (generate once and keep secret)
- `DATABASE_URL` — optional, defaults to `sqlite:///./data.db`
- `YOUTUBE_API_KEY`, `YOUTUBE_CLIENT_ID`, `YOUTUBE_CLIENT_SECRET`
- `SPOTIFY_CLIENT_ID`, `SPOTIFY_CLIENT_SECRET`
- `SOUNDCLOUD_CLIENT_ID`, `SOUNDCLOUD_CLIENT_SECRET`
- `APPLE_MUSIC_DEVELOPER_TOKEN` — store via `/auth/apple/developer-token`
- Redirect URIs (optional): `SPOTIFY_REDIRECT_URI`, `YOUTUBE_REDIRECT_URI`, `SOUNDCLOUD_REDIRECT_URI`

Run tests

```bash
python -m pytest -q
```

Database & token security
- Database models are in `app/models.py`. Key tables:
	- `artists` — basic artist metadata
	- `oauth_tokens` — encrypted `access_token` and `refresh_token` stored as text
- Token encryption uses Fernet. For production use a managed key service (KMS/Secrets Manager), not an env var.

API reference (backend endpoints)

Base health:
- `GET /health` — returns `{"status":"ok"}`

Public connector data (catalog/public metrics):
- `GET /connectors/{platform}/public?id={id}` — fetches public metadata for a platform resource.
	- `platform` values: `youtube`, `spotify`, `apple`, `soundcloud`
	- Query param: `id` — platform-specific id (YouTube video id, Spotify track id, Apple song id, SoundCloud track id)
	- Example request: `GET /connectors/spotify/public?id=3n3Ppam7vgaVa1iaRUc9Lp`
	- Example response (Spotify):

```json
{
	"platform": "spotify",
	"data": {"id": "3n3Ppam7vgaVa1iaRUc9Lp", "title": "Sample", "popularity": 55, "audio_features": {...}}
}
```

OAuth onboarding and private metrics
- `GET /auth/spotify/login` — redirect user to Spotify consent (uses `SPOTIFY_REDIRECT_URI` or default)
- `GET /auth/spotify/callback?code=...` — callback; exchanges code for tokens and stores them encrypted in `oauth_tokens`
- `GET /auth/youtube/login` and `GET /auth/youtube/callback` — Google OAuth for YouTube analytics scopes
- `GET /auth/soundcloud/login` and `GET /auth/soundcloud/callback` — SoundCloud OAuth
- `POST /auth/apple/developer-token` — accept `{ "developer_token": "<token>" }` and store encrypted; used for Apple Music catalog access

Notes about OAuth flows
- After an artist completes the OAuth flow, the encrypted tokens are stored. Use these stored credentials to call private analytics endpoints (you must implement background jobs to refresh tokens and fetch metrics).
- Spotify: uses Authorization Code flow. For public catalog requests we use Client Credentials to fetch audio features.
- YouTube: to access channel analytics the artist must grant access to their channel (scopes used in `auth`)
- SoundCloud: supports authorization code flow; many endpoints also accept `client_id` for public data.

Connector behavior and fallbacks
- If API keys/credentials are not configured the connectors return safe stubs so the backend remains testable.
- For production, providing credentials enables real calls:
	- Spotify — calls `/v1/tracks/{id}` and `/v1/audio-features/{id}` (Client Credentials for public catalog)
	- YouTube — calls `videos` endpoint with `part=snippet,statistics`
	- Apple — calls `catalog/{storefront}/songs/{id}` when `APPLE_MUSIC_DEVELOPER_TOKEN` is provided
	- SoundCloud — calls `/tracks/{id}` with `client_id`

Frontend integration examples
- To show a track's public metadata the frontend requests:

```
GET /connectors/{platform}/public?id={id}
```

- To begin onboarding an artist for Spotify private metrics the frontend opens:

```
GET /auth/spotify/login
```

- After the artist grants consent they will be redirected back to `/auth/spotify/callback`; the backend stores tokens and returns a simple JSON success payload. Frontend should poll or redirect the artist to a confirmation UI.

Persistence and metrics ingestion (next steps)
- Implement background jobs (Celery, RQ, or simple scheduled scripts) to:
	1. Refresh OAuth tokens when nearing expiry
	2. Pull private analytics (stream counts, audiences, regions) using stored credentials
	3. Normalize metrics into timeseries tables for analysis

Development notes & troubleshooting
- If you see token/encryption errors ensure `FERNET_KEY` is set and consistent across runs.
- To inspect the DB during development use `sqlitebrowser` or `sqlite3 data.db`.

Roadmap suggestions
- Add tables for `metrics` and `ingestion_jobs` and implement worker processes to fetch and persist platform metrics.
- Add authentication and role-based access to the backend so artists can only access their own data.
- Add integrations with third-party aggregators (Chartmetric, Soundcharts) for richer historical data where direct platform APIs are limited.

Files of interest
- App entry: [app/main.py](app/main.py#L1)
- DB config: [app/db.py](app/db.py#L1)
- Models: [app/models.py](app/models.py#L1)
- Connectors: [app/connectors](app/connectors)
- OAuth routes: [app/auth.py](app/auth.py#L1)

If you'd like, I can now implement:
- background ingestion worker to persist metrics, or
- frontend example app that demonstrates onboarding and showing public metrics.

