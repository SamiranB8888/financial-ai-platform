from pathlib import Path

from fastapi.testclient import TestClient

from app.main import app
from tests.document_test_data import (
    VALID_FINANCIAL_DOCUMENT,
    expected_financial_data,
)


client = TestClient(app)

VALID_PDF_BYTES = (
    Path(__file__).parent / "fixtures" / "valid_financial_statement.pdf"
).read_bytes()


def test_document_upload_returns_success():

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.txt",
                VALID_FINANCIAL_DOCUMENT,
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
                VALID_FINANCIAL_DOCUMENT,
                "text/plain",
            )
        },
    )

    data = response.json()
    expected = expected_financial_data()

    assert data["message"] == "Document uploaded successfully"
    assert data["current_assets"] == expected["current_assets"]
    assert data["current_liabilities"] == expected["current_liabilities"]
    assert data["net_assets_beginning"] == expected["net_assets_beginning"]
    assert data["net_assets_end"] == expected["net_assets_end"]
    assert data["change_in_net_assets"] == expected["change_in_net_assets"]
    assert data["extraordinary_loss"] == expected["extraordinary_loss"]


def test_document_upload_accepts_pdf_file():

    response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.pdf",
                VALID_PDF_BYTES,
                "application/pdf",
            )
        },
    )

    assert response.status_code == 200

    data = response.json()
    expected = expected_financial_data()

    assert data["message"] == "Document uploaded successfully"
    assert data["current_assets"] == expected["current_assets"]
    assert data["current_liabilities"] == expected["current_liabilities"]
    assert data["net_assets_beginning"] == expected["net_assets_beginning"]
    assert data["net_assets_end"] == expected["net_assets_end"]
    assert data["change_in_net_assets"] == expected["change_in_net_assets"]
    assert data["extraordinary_loss"] == expected["extraordinary_loss"]

