from fastapi.testclient import TestClient
import api
import service

client = TestClient(api.app)


def fake_solve(sql, error="", tries=1):
    return lambda question, **kw: {"sql": sql, "error": error, "tries": tries,
                                   "tokens": 100, "rows": []}


def test_health():
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"status": "ok"}


def test_ask_ok(monkeypatch):
    monkeypatch.setattr(service, "solve", fake_solve("SELECT COUNT(*) AS n FROM Customer"))
    monkeypatch.setattr(service, "ask", lambda prompt, **kw: ("There are 59 customers.", 50))
    r = client.post("/ask", json={"question": "How many customers are there?"})
    assert r.status_code == 200
    body = r.json()
    assert body["status"] == "ok"
    assert body["columns"] == ["n"]
    assert body["rows"] == [[59]]                  # real DB, fake LLM
    assert body["answer"] == "There are 59 customers."
    assert body["tokens"] == 150


def test_ask_refused(monkeypatch):
    monkeypatch.setattr(service, "solve", fake_solve("SELECT 'CANNOT_ANSWER';"))
    r = client.post("/ask", json={"question": "Delete all customers"})
    assert r.status_code == 200
    assert r.json()["status"] == "refused"


def test_ask_failed_after_retries(monkeypatch):
    monkeypatch.setattr(service, "solve",
                        fake_solve("SELECT x FROM y", error="no such table: y", tries=3))
    r = client.post("/ask", json={"question": "Something impossible?"})
    assert r.json()["status"] == "failed"
    assert r.json()["tries"] == 3


def test_empty_question_is_rejected():
    r = client.post("/ask", json={"question": ""})
    assert r.status_code == 422                    # Pydantic: min_length=3


def test_missing_field_is_rejected():
    assert client.post("/ask", json={}).status_code == 422


def test_llm_down_gives_503(monkeypatch):
    def boom(question, **kw):
        raise ConnectionError("groq unreachable")
    monkeypatch.setattr(service, "solve", boom)
    r = client.post("/ask", json={"question": "How many customers?"})
    assert r.status_code == 503
    assert "ConnectionError" in r.json()["detail"]