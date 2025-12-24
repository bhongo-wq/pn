from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"


def test_youtube_public():
    r = client.get("/connectors/youtube/public", params={"id": "abc"})
    assert r.status_code == 200
    j = r.json()
    assert j["platform"] == "youtube"
    assert j["data"]["id"] == "abc"


def test_soundcloud_public():
    r = client.get("/connectors/soundcloud/public", params={"id": "sc123"})
    assert r.status_code == 200
    j = r.json()
    assert j["platform"] == "soundcloud"
    # when SoundCloud client id is not configured the stub returns same id
    assert j["data"]["id"] == "sc123"
