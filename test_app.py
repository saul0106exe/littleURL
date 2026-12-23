from app import app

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