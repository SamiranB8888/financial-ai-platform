from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_agent_ask_endpoint():
    response = client.post(
        "/api/v1/agent/ask",
        json={
            "question": "What is the current ratio?"
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert "question" in data
    assert "answer" in data

    assert data["question"] == "What is the current ratio?"
    assert len(data["answer"]) > 0

    