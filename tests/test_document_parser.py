import pytest

from app.infrastructure.parsers.fake_document_parser import FakeDocumentParser
from app.infrastructure.parsers.text_document_parser import TextDocumentParser


VALID_TEXT_DOCUMENT = """\
current_assets: 85718
current_liabilities: 2577
net_assets_beginning: 100000
net_assets_end: 270984
change_in_net_assets: 170984
extraordinary_loss: -3126
revenue: 500000
"""


def test_fake_document_parser_returns_financial_statement():

    parser = FakeDocumentParser()

    statement = parser.parse(b"ignored content")

    assert statement.current_assets == 85718
    assert statement.current_liabilities == 2577
    assert statement.net_assets_beginning == 100000
    assert statement.net_assets_end == 270984
    assert statement.change_in_net_assets == 170984
    assert statement.extraordinary_loss == -3126
    assert statement.revenue == 500000


def test_text_document_parser_parses_valid_structured_input():

    parser = TextDocumentParser()

    statement = parser.parse(VALID_TEXT_DOCUMENT.encode("utf-8"))

    assert statement.current_assets == 85718
    assert statement.current_liabilities == 2577
    assert statement.net_assets_beginning == 100000
    assert statement.net_assets_end == 270984
    assert statement.change_in_net_assets == 170984
    assert statement.extraordinary_loss == -3126
    assert statement.revenue == 500000


def test_text_document_parser_rejects_empty_content():

    parser = TextDocumentParser()

    with pytest.raises(
        ValueError,
        match="Document content cannot be empty.",
    ):
        parser.parse(b"")


def test_text_document_parser_rejects_invalid_line_format():

    parser = TextDocumentParser()
    content = b"current_assets 85718"

    with pytest.raises(
        ValueError,
        match="Invalid line format at line 1",
    ):
        parser.parse(content)


def test_text_document_parser_rejects_invalid_numeric_value():

    parser = TextDocumentParser()
    content = b"current_assets: not-a-number"

    with pytest.raises(
        ValueError,
        match="Invalid numeric value at line 1",
    ):
        parser.parse(content)


def test_text_document_parser_rejects_missing_required_fields():

    parser = TextDocumentParser()
    content = b"""\
current_assets: 85718
current_liabilities: 2577
"""

    with pytest.raises(
        ValueError,
        match="Document is missing required fields:",
    ):
        parser.parse(content)
