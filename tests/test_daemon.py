from fastapi.testclient import TestClient

from sieve.daemon import app

client = TestClient(app)


def test_health_identifies_the_sieve_daemon() -> None:
    response = client.get("/health")
    assert response.status_code == 200
    body = response.json()
    assert body["app"] == "sieve"
    assert body["status"] == "ok"


def test_compress_and_recover_the_original() -> None:
    text = "\n".join(f"INFO line {i}" for i in range(2000))
    text += "\nERROR boom in checkout"
    response = client.post("/compress", json={"text": text, "budget": 200})
    assert response.status_code == 200
    body = response.json()
    assert "ERROR boom" in body["text"]
    assert body["tokens_after"] <= 200
    assert body["ref"]
    original = client.get("/original/" + body["ref"])
    assert original.status_code == 200
    assert "ERROR boom" in original.json()["text"]
    assert original.json()["text"] == text


def test_stats_counts_the_compress_call() -> None:
    before = client.get("/stats").json()["calls"]
    client.post("/compress", json={"text": "ERROR x\n" * 1000, "budget": 100})
    after = client.get("/stats").json()
    assert after["calls"] == before + 1
    assert after["saved"] > 0


def test_unknown_ref_is_a_404() -> None:
    response = client.get("/original/0000000000000000")
    assert response.status_code == 404
