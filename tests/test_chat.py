from fastapi.testclient import TestClient
from app.main import app

client = TestClient(app)

def test_chat_stub():
    r = client.post("/chat/ask", json={"message": "hola"})
    assert r.status_code == 200
    assert "reply" in r.json()
