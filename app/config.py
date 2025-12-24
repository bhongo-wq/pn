from pydantic import BaseSettings


class Settings(BaseSettings):
    youtube_api_key: str | None = None
    spotify_client_id: str | None = None
    spotify_client_secret: str | None = None
    soundcloud_client_id: str | None = None
    soundcloud_client_secret: str | None = None

    class Config:
        env_file = ".env"


settings = Settings()
