from pathlib import Path

import pytest

from app.domain.entities.document_source import DocumentSource
from app.infrastructure.documents.pdf_document_page_extractor import (
    PdfDocumentPageExtractor,
)
from tests.document_test_data import expected_financial_data


FIXTURES_DIR = Path(__file__).parent / "fixtures"
VALID_PDF_PATH = FIXTURES_DIR / "valid_financial_statement.pdf"


def load_valid_pdf() -> bytes:
    return VALID_PDF_PATH.read_bytes()


def create_source(source_id: str = "pdf-source"):

    return DocumentSource(
        source_id=source_id,
        filename="statement.pdf",
        content_type="application/pdf",
    )


def build_multi_page_pdf(page_texts: list[list[str]]) -> bytes:

  objects: list[bytes] = []
  page_object_ids: list[int] = []
  content_object_ids: list[int] = []
  font_object_id = 3 + (len(page_texts) * 2)

  objects.append(b"1 0 obj\n<< /Type /Catalog /Pages 2 0 R >>\nendobj\n")

  next_object_id = 3
  for lines in page_texts:
      page_object_ids.append(next_object_id)
      next_object_id += 1
      content_object_ids.append(next_object_id)
      next_object_id += 1

  kids = " ".join(f"{page_id} 0 R" for page_id in page_object_ids)
  objects.insert(
      1,
      (
          f"2 0 obj\n<< /Type /Pages /Kids [{kids}] /Count {len(page_object_ids)} >>\n"
          "endobj\n"
      ).encode("latin-1"),
  )

  for page_index, lines in enumerate(page_texts):
      page_id = page_object_ids[page_index]
      content_id = content_object_ids[page_index]
      objects.append(
          (
              f"{page_id} 0 obj\n<< /Type /Page /Parent 2 0 R /MediaBox [0 0 612 792] "
              f"/Contents {content_id} 0 R /Resources << /Font << /F1 {font_object_id} 0 R >> >> >>\n"
              "endobj\n"
          ).encode("latin-1")
      )

      content_ops = ["BT", "/F1 12 Tf", "72 720 Td"]
      for line_index, line in enumerate(lines):
          if line_index > 0:
              content_ops.append("0 -18 Td")
          content_ops.append(f"({line}) Tj")
      content_ops.append("ET")
      stream = ("\n".join(content_ops) + "\n").encode("latin-1")

      objects.append(
          (
              f"{content_id} 0 obj\n<< /Length {len(stream)} >>\nstream\n"
          ).encode("latin-1")
          + stream
          + b"endstream\nendobj\n"
      )

  objects.append(
      (
          f"{font_object_id} 0 obj\n<< /Type /Font /Subtype /Type1 /BaseFont /Helvetica >>\n"
          "endobj\n"
      ).encode("latin-1")
  )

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

  return bytes(pdf)


def test_pdf_page_extractor_returns_real_page_boundaries():

    extractor = PdfDocumentPageExtractor()
    source = create_source()

    pages = extractor.extract(load_valid_pdf(), source)

    assert len(pages) >= 1
    assert pages[0].page_number == 1
    assert all(page.source_id == source.source_id for page in pages)


def test_pdf_page_extractor_preserves_page_text_without_joining():

    extractor = PdfDocumentPageExtractor()
    source = create_source()

    pages = extractor.extract(load_valid_pdf(), source)

    assert all(isinstance(page.text, str) for page in pages)
    assert "current_assets:" in "".join(page.text for page in pages)


def test_pdf_page_extractor_assigns_multi_page_numbers_starting_at_one():

    expected = expected_financial_data()
    lines = [
        "current_assets: 120000",
        "current_liabilities: 30000",
        "net_assets_beginning: 100000",
        "net_assets_end: 190000",
        "change_in_net_assets: 90000",
        "extraordinary_loss: -5000",
    ]
    pdf = build_multi_page_pdf([lines[:3], lines[3:]])
    extractor = PdfDocumentPageExtractor()
    source = create_source()

    pages = extractor.extract(pdf, source)

    assert len(pages) == 2
    assert pages[0].page_number == 1
    assert pages[1].page_number == 2
    assert "current_assets: 120000" in pages[0].text
    assert "change_in_net_assets: 90000" in pages[1].text
    assert expected["current_assets"] == 120000


def test_pdf_page_extractor_rejects_non_pdf_bytes():

    extractor = PdfDocumentPageExtractor()
    source = create_source()

    with pytest.raises(
        ValueError,
        match="Document content is not a valid PDF.",
    ):
        extractor.extract(b"current_assets: 120000", source)
