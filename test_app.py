from app import app
import time

client = app.test_client()

def test_shorten_then_redirect():
    made = client.post("/shorten", json={"url": "https://example.com/long"})
    assert made.status_code == 201
    code = made.get_json()["short_url"].split("/")[-1]

    visit = client.get("/" + code)
    assert visit.status_code == 302
    assert visit.headers["Location"] == "https://example.com/long"

def test_rejects_bad_url():
    assert client.post("/shorten", json={"url": "banana"}).status_code == 400

def test_unknown_code():
    assert client.get("/nope").status_code == 404

def test_stats_counts_clicks():
    made = client.post("/shorten", json={"url": "https://example.com"})
    code = made.get_json()["short_url"].split("/")[-1]
    client.get("/" + code)
    client.get("/" + code)
    assert client.get("/stats/" + code).get_json()["clicks"] == 2

def test_expired_link(monkeypatch):
    made = client.post("/shorten", json={"url": "https://example.com", "days": 1})
    code = made.get_json()["short_url"].split("/")[-1]
    assert client.get("/" + code).status_code == 302

    two_days_later = time.time() + 2 * 24 * 60 * 60
    monkeypatch.setattr("app.time.time", lambda: two_days_later)
    assert client.get("/" + code).status_code == 410

def test_rejects_bad_days():
    bad = {"url": "https://example.com", "days": -1}
    assert client.post("/shorten", json=bad).status_code == 400