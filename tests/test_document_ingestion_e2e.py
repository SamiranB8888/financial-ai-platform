from pathlib import Path

from fastapi.testclient import TestClient

from app.dependencies.agent import financial_data_repository
from app.dependencies.documents import get_ingest_document_use_case
from app.infrastructure.parsers.composite_document_parser import (
    CompositeDocumentParser,
)
from app.main import app
from tests.document_test_data import (
    VALID_FINANCIAL_DOCUMENT,
    expected_financial_data,
)


client = TestClient(app)

VALID_PDF_BYTES = (
    Path(__file__).parent / "fixtures" / "valid_financial_statement.pdf"
).read_bytes()


def test_get_ingest_document_use_case_uses_composite_document_parser():

    use_case = get_ingest_document_use_case()

    assert isinstance(use_case.parser, CompositeDocumentParser)


def test_ingest_structured_text_through_use_case_saves_to_shared_repository():

    use_case = get_ingest_document_use_case()
    expected = expected_financial_data()

    result = use_case.execute(VALID_FINANCIAL_DOCUMENT)

    assert result.current_assets == expected["current_assets"]
    assert result.current_liabilities == expected["current_liabilities"]
    assert result.net_assets_beginning == expected["net_assets_beginning"]
    assert result.net_assets_end == expected["net_assets_end"]
    assert result.change_in_net_assets == expected["change_in_net_assets"]
    assert result.extraordinary_loss == expected["extraordinary_loss"]

    saved_data = financial_data_repository.get_financial_data()

    assert saved_data.current_assets == expected["current_assets"]
    assert saved_data.current_liabilities == expected["current_liabilities"]
    assert saved_data.net_assets_beginning == expected["net_assets_beginning"]
    assert saved_data.net_assets_end == expected["net_assets_end"]
    assert saved_data.change_in_net_assets == expected["change_in_net_assets"]
    assert saved_data.extraordinary_loss == expected["extraordinary_loss"]


def test_upload_then_ask_uses_ingested_financial_data():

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
            "question": "What is the current ratio?"
        },
    )

    assert ask_response.status_code == 200

    data = ask_response.json()

    assert data["question"] == "What is the current ratio?"
    assert "Current ratio: 4.00" in data["answer"]


def test_upload_pdf_then_ask_uses_ingested_financial_data():

    upload_response = client.post(
        "/api/v1/documents/upload",
        files={
            "file": (
                "statement.pdf",
                VALID_PDF_BYTES,
                "application/pdf",
            )
        },
    )

    assert upload_response.status_code == 200

    upload_data = upload_response.json()
    expected = expected_financial_data()

    assert upload_data["current_assets"] == expected["current_assets"]
    assert upload_data["current_liabilities"] == expected["current_liabilities"]

    ask_response = client.post(
        "/api/v1/agent/ask",
        json={
            "question": "What is the current ratio?"
        },
    )

    assert ask_response.status_code == 200

    data = ask_response.json()

    assert data["question"] == "What is the current ratio?"
    assert "Current ratio: 4.00" in data["answer"]
