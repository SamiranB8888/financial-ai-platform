import pytest

from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)


def test_formats_current_ratio():

    result = FinancialAnalysisResult(
        metric="current_ratio",
        value=33.2627,
        unit="ratio",
    )

    formatter = FinancialResultFormatter()

    assert formatter.format(result) == "Current ratio: 33.26"


def test_formats_net_asset_change():

    result = FinancialAnalysisResult(
        metric="net_asset_change",
        value=170984,
        unit="currency",
    )

    formatter = FinancialResultFormatter()

    assert formatter.format(result) == "Net asset change: 170984.00"


def test_formats_percentage_change():

    result = FinancialAnalysisResult(
        metric="percentage_change",
        value=170.984,
        unit="percent",
    )

    formatter = FinancialResultFormatter()

    assert formatter.format(result) == "Percentage change: 170.98%"


def test_formats_extraordinary_loss():

    result = FinancialAnalysisResult(
        metric="extraordinary_loss",
        value=3120,
        unit="currency",
    )

    formatter = FinancialResultFormatter()

    assert formatter.format(result) == "Extraordinary loss: 3120.00"


def test_rejects_unsupported_metric():

    result = FinancialAnalysisResult(
        metric="unknown_metric",
        value=100,
        unit="currency",
    )

    formatter = FinancialResultFormatter()

    with pytest.raises(
        ValueError,
        match="Unsupported financial metric",
    ):
        formatter.format(result)

        