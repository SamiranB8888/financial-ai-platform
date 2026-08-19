import pytest

from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_trend_analyzer import FinancialTrendAnalyzer


def create_financial_data(
    net_assets_beginning: float,
    net_assets_end: float,
) -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=net_assets_beginning,
        net_assets_end=net_assets_end,
        change_in_net_assets=net_assets_end - net_assets_beginning,
        extraordinary_loss=0,
    )


def test_net_assets_trend_positive_growth():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=100000,
        net_assets_end=270984,
    )

    result = analyzer.analyze("net_assets", financial_data)

    assert result.metric == "net_assets"
    assert result.prior_value == 100000
    assert result.current_value == 270984
    assert result.absolute_change == 170984
    assert round(result.percentage_change, 2) == 170.98
    assert result.unit == "currency"


def test_net_assets_trend_negative_growth():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=270984,
        net_assets_end=100000,
    )

    result = analyzer.analyze("net_assets", financial_data)

    assert result.absolute_change == -170984
    assert round(result.percentage_change, 2) == -63.10


def test_net_assets_trend_zero_change():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=100000,
        net_assets_end=100000,
    )

    result = analyzer.analyze("net_assets", financial_data)

    assert result.absolute_change == 0
    assert result.percentage_change == 0


def test_net_assets_trend_rejects_zero_prior_value():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=0,
        net_assets_end=170984,
    )

    with pytest.raises(ValueError, match="Beginning value cannot be zero."):
        analyzer.analyze("net_assets", financial_data)


def test_unsupported_trend_metric_raises_value_error():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=100000,
        net_assets_end=270984,
    )

    with pytest.raises(
        ValueError,
        match="Unsupported financial trend metric: revenue",
    ):
        analyzer.analyze("revenue", financial_data)


def test_net_assets_trend_is_deterministic():

    analyzer = FinancialTrendAnalyzer()
    financial_data = create_financial_data(
        net_assets_beginning=100000,
        net_assets_end=270984,
    )

    first_result = analyzer.analyze("net_assets", financial_data)
    second_result = analyzer.analyze("net_assets", financial_data)

    assert first_result == second_result
