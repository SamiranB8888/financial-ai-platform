from fastapi.testclient import TestClient

from app.main import app


client = TestClient(app)


def test_document_upload_returns_success():

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.txt",
                b"sample document content",
                "text/plain",
            )
        },
    )

    assert response.status_code == 200


def test_document_upload_returns_expected_financial_data():

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.txt",
                b"sample document content",
                "text/plain",
            )
        },
    )

    data = response.json()

    assert data["message"] == "Document uploaded successfully"
    assert data["current_assets"] == 85718
    assert data["current_liabilities"] == 2577
    assert data["net_assets_beginning"] == 100000
    assert data["net_assets_end"] == 270984
    assert data["change_in_net_assets"] == 170984
    assert data["extraordinary_loss"] == -3126
