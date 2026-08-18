from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_metrics import FinancialMetrics
import pytest


def test_current_ratio():
    financial_data = FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )

    metrics = FinancialMetrics(financial_data)

    assert round(metrics.current_ratio(), 2) == 33.26


def test_net_asset_change():
    financial_data = FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )

    metrics = FinancialMetrics(financial_data)

    assert metrics.net_asset_change() == 170984


def test_net_asset_change_percentage():
    financial_data = FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )

    metrics = FinancialMetrics(financial_data)

    assert round(metrics.net_asset_change_percentage(), 2) == 170.98


def test_current_ratio_rejects_zero_current_liabilities():
    financial_data = FinancialData(
        current_assets=85718,
        current_liabilities=0,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )

    metrics = FinancialMetrics(financial_data)

    with pytest.raises(
        ValueError,
        match="Current liabilities cannot be zero."
    ):
        metrics.current_ratio()


def test_net_asset_change_percentage_rejects_zero_beginning_assets():
    financial_data = FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=0,
        net_assets_end=170984,
        change_in_net_assets=170984,
        extraordinary_loss=0,
    )

    metrics = FinancialMetrics(financial_data)

    with pytest.raises(
        ValueError,
        match="Beginning net assets cannot be zero."
    ):
        metrics.net_asset_change_percentage()