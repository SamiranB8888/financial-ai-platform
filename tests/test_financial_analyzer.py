import pytest

from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer


def create_financial_data():
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


def test_analyze_current_ratio():

    analyzer = FinancialAnalyzer()

    result = analyzer.analyze(
        "current_ratio",
        create_financial_data(),
    )

    assert result.metric == "current_ratio"
    assert round(result.value, 2) == 33.26
    assert result.unit == "ratio"


def test_analyze_net_asset_change():

    analyzer = FinancialAnalyzer()

    result = analyzer.analyze(
        "net_asset_change",
        create_financial_data(),
    )

    assert result.metric == "net_asset_change"
    assert result.value == 170984
    assert result.unit == "currency"


def test_analyze_percentage_change():

    analyzer = FinancialAnalyzer()

    result = analyzer.analyze(
        "percentage_change",
        create_financial_data(),
    )

    assert round(result.value, 2) == 170.98
    assert result.metric == "percentage_change"
    assert result.unit == "percent"


def test_analyze_extraordinary_loss():

    analyzer = FinancialAnalyzer()

    result = analyzer.analyze(
        "extraordinary_loss",
        create_financial_data(),
    )

    assert result.metric == "extraordinary_loss"
    assert result.value == -3126
    assert result.unit == "currency"


def test_analyze_unsupported_metric():

    analyzer = FinancialAnalyzer()

    with pytest.raises(
        ValueError,
        match="Unsupported financial metric",
    ):
        analyzer.analyze(
            "unknown_metric",
            create_financial_data(),
        )

        