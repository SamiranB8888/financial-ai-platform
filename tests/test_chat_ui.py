from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_root_returns_chat_page():

    response = client.get("/")

    assert response.status_code == 200
    assert "text/html" in response.headers["content-type"]


def test_root_html_contains_chat_ui_elements():

    response = client.get("/")

    html = response.text

    assert "Financial AI Assistant" in html
    assert 'id="message-list"' in html
    assert 'id="question-input"' in html
    assert 'id="send-button"' in html
    assert 'id="chat-form"' in html


def test_static_javascript_is_accessible():

    response = client.get("/app.js")

    assert response.status_code == 200
    assert "javascript" in response.headers["content-type"]
    assert "/api/v1/agent/ask" in response.text


def test_static_css_is_accessible():

    response = client.get("/styles.css")

    assert response.status_code == 200
    assert "text/css" in response.headers["content-type"]
    assert ".message-list" in response.text


def test_health_endpoint_remains_available():

    response = client.get("/api/v1/health")

    assert response.status_code == 200
    assert response.json()["status"] == "healthy"


def test_agent_ask_endpoint_remains_available():

    response = client.post(
        "/api/v1/agent/ask",
        json={
            "question": "What is the current ratio?",
        },
    )

    assert response.status_code == 200

    data = response.json()

    assert data["question"] == "What is the current ratio?"
    assert len(data["answer"]) > 0
