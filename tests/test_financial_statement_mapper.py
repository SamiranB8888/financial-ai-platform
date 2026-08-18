import pytest

from app.domain.entities.financial_statement import FinancialStatement
from app.domain.services.financial_statement_mapper import (
    FinancialStatementMapper,
)


def create_complete_statement() -> FinancialStatement:
    return FinancialStatement(
        revenue=500000,
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


def test_maps_complete_financial_statement_to_financial_data():

    mapper = FinancialStatementMapper()
    statement = create_complete_statement()

    financial_data = mapper.map(statement)

    assert financial_data.current_assets == 85718
    assert financial_data.current_liabilities == 2577
    assert financial_data.net_assets_beginning == 100000
    assert financial_data.net_assets_end == 270984
    assert financial_data.change_in_net_assets == 170984
    assert financial_data.extraordinary_loss == -3126


def test_maps_all_relevant_financial_fields():

    mapper = FinancialStatementMapper()
    statement = FinancialStatement(
        current_assets=10000,
        current_liabilities=2000,
        net_assets_beginning=50000,
        net_assets_end=60000,
        change_in_net_assets=10000,
        extraordinary_loss=0,
    )

    financial_data = mapper.map(statement)

    assert financial_data.current_assets == 10000
    assert financial_data.current_liabilities == 2000
    assert financial_data.net_assets_beginning == 50000
    assert financial_data.net_assets_end == 60000
    assert financial_data.change_in_net_assets == 10000
    assert financial_data.extraordinary_loss == 0


def test_rejects_statement_with_missing_required_fields():

    mapper = FinancialStatementMapper()
    statement = FinancialStatement(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
    )

    with pytest.raises(
        ValueError,
        match="FinancialStatement is missing required fields: "
        "extraordinary_loss",
    ):
        mapper.map(statement)


def test_rejects_statement_with_multiple_missing_fields():

    mapper = FinancialStatementMapper()
    statement = FinancialStatement(
        current_assets=85718,
        current_liabilities=2577,
    )

    with pytest.raises(
        ValueError,
        match="FinancialStatement is missing required fields:",
    ):
        mapper.map(statement)
