from fastapi.testclient import TestClient

from app.main import app
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT


client = TestClient(app)


def test_agent_ask_response_contract_unchanged_after_document_upload():

    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.txt",
                VALID_FINANCIAL_DOCUMENT,
                "text/plain",
            )
        },
    )

    assert upload_response.status_code == 200

    ask_response = client.post(
        "/api/v1/agent/ask",
        json={
            "question": "What is the current ratio?",
        },
    )

    assert ask_response.status_code == 200

    data = ask_response.json()

    assert set(data.keys()) == {"question", "answer"}
    assert data["question"] == "What is the current ratio?"
    assert isinstance(data["answer"], str)
    assert len(data["answer"]) > 0
