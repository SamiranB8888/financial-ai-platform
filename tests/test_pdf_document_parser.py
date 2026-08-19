from pathlib import Path

import pytest

from app.infrastructure.parsers.pdf_document_parser import PdfDocumentParser
from tests.document_test_data import expected_financial_data


FIXTURES_DIR = Path(__file__).parent / "fixtures"
VALID_PDF_PATH = FIXTURES_DIR / "valid_financial_statement.pdf"


def load_valid_pdf() -> bytes:
    return VALID_PDF_PATH.read_bytes()


def test_pdf_document_parser_parses_valid_pdf():

    parser = PdfDocumentParser()
    expected = expected_financial_data()

    statement = parser.parse(load_valid_pdf())

    assert statement.current_assets == expected["current_assets"]
    assert statement.current_liabilities == expected["current_liabilities"]
    assert statement.net_assets_beginning == expected["net_assets_beginning"]
    assert statement.net_assets_end == expected["net_assets_end"]
    assert statement.change_in_net_assets == expected["change_in_net_assets"]
    assert statement.extraordinary_loss == expected["extraordinary_loss"]
    assert statement.revenue == 500000


def test_pdf_document_parser_rejects_non_pdf_bytes():

    parser = PdfDocumentParser()

    with pytest.raises(
        ValueError,
        match="Document content is not a valid PDF.",
    ):
        parser.parse(b"current_assets: 120000")


def test_pdf_document_parser_rejects_empty_content():

    parser = PdfDocumentParser()

    with pytest.raises(
        ValueError,
        match="Document content is not a valid PDF.",
    ):
        parser.parse(b"")


def test_pdf_document_parser_rejects_corrupt_pdf():

    parser = PdfDocumentParser()

    with pytest.raises(
        ValueError,
        match="Unable to read PDF document:",
    ):
        parser.parse(b"%PDF-1.4\nnot a real pdf")


def test_pdf_document_parser_rejects_pdf_with_no_extractable_text():

    # Minimal valid PDF with an empty content stream
    empty_text_pdf = (
        b"%PDF-1.4\n"
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n"
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n"
        b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
        b"/Contents 4 0 R >>\nendobj\n"
        b"4 0 obj\n<< /Length 0 >>\nstream\n"
        b"endstream\nendobj\n"
        b"xref\n0 5\n"
        b"0000000000 65535 f \n"
        b"0000000009 00000 n \n"
        b"0000000058 00000 n \n"
        b"0000000115 00000 n \n"
        b"0000000214 00000 n \n"
        b"trailer\n<< /Size 5 /Root 1 0 R >>\n"
        b"startxref\n263\n%%EOF\n"
    )

    parser = PdfDocumentParser()

    with pytest.raises(
        ValueError,
        match="PDF document contains no extractable text.",
    ):
        parser.parse(empty_text_pdf)


def test_pdf_document_parser_propagates_text_parser_errors():

    # Valid PDF whose text is missing required financial fields
    lines = ["current_assets: 120000", "current_liabilities: 30000"]
    content_ops = ["BT", "/F1 12 Tf", "72 720 Td"]
    for i, line in enumerate(lines):
        if i > 0:
            content_ops.append("0 -18 Td")
        content_ops.append(f"({line}) Tj")
    content_ops.append("ET")
    stream = ("\n".join(content_ops) + "\n").encode("latin-1")

    objects = [
        b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n",
        b"2 0 obj\n<< /Type /Pages /Kids [3 0 R] /Count 1 >>\nendobj\n",
        (
            b"3 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
            b"/Contents 4 0 R /Resources << /Font << /F1 5 0 R >> >> >>\n"
            b"endobj\n"
        ),
        (
            f"4 0 obj\n<< /Length {len(stream)} >>\nstream\n".encode("latin-1")
            + stream
            + b"endstream\nendobj\n"
        ),
        b"5 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\nendobj\n",
    ]

    pdf = bytearray(b"%PDF-1.4\n")
    offsets = [0]
    for obj in objects:
        offsets.append(len(pdf))
        pdf.extend(obj)

    xref_pos = len(pdf)
    pdf.extend(f"xref\n0 {len(offsets)}\n".encode("latin-1"))
    pdf.extend(b"0000000000 65535 f \n")
    for offset in offsets[1:]:
        pdf.extend(f"{offset:010d} 00000 n \n".encode("latin-1"))
    pdf.extend(
        f"trailer\n<< /Size {len(offsets)} /Root 1 0 R >>\n"
        f"startxref\n{xref_pos}\n%%EOF\n".encode("latin-1")
    )

    parser = PdfDocumentParser()

    with pytest.raises(
        ValueError,
        match="Document is missing required fields:",
    ):
        parser.parse(bytes(pdf))
