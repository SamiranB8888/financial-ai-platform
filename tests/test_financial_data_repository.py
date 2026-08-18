from app.domain.entities.financial_data import FinancialData
from app.infrastructure.repositories.financial_data_repository import (
    InMemoryFinancialDataRepository,
)


def test_repository_returns_financial_data():
    repository = InMemoryFinancialDataRepository()

    financial_data = repository.get_financial_data()

    assert financial_data.current_assets == 85718
    assert financial_data.current_liabilities == 2577


def test_save_financial_data():
    repository = InMemoryFinancialDataRepository()

    new_data = FinancialData(
        current_assets=100000,
        current_liabilities=5000,
        net_assets_beginning=200000,
        net_assets_end=300000,
        change_in_net_assets=100000,
        extraordinary_loss=-500,
    )

    repository.save_financial_data(new_data)

    saved_data = repository.get_financial_data()

    assert saved_data.current_assets == 100000
    assert saved_data.current_liabilities == 5000
    assert saved_data.net_assets_beginning == 200000
    assert saved_data.net_assets_end == 300000
    assert saved_data.change_in_net_assets == 100000
    assert saved_data.extraordinary_loss == -500


def test_save_financial_data_replaces_existing_data():
    repository = InMemoryFinancialDataRepository()

    first_data = FinancialData(
        current_assets=10000,
        current_liabilities=1000,
        net_assets_beginning=50000,
        net_assets_end=60000,
        change_in_net_assets=10000,
        extraordinary_loss=0,
    )
    second_data = FinancialData(
        current_assets=20000,
        current_liabilities=2000,
        net_assets_beginning=80000,
        net_assets_end=90000,
        change_in_net_assets=10000,
        extraordinary_loss=-100,
    )

    repository.save_financial_data(first_data)
    repository.save_financial_data(second_data)

    saved_data = repository.get_financial_data()

    assert saved_data.current_assets == 20000
    assert saved_data.current_liabilities == 2000
    assert saved_data.net_assets_beginning == 80000
    assert saved_data.net_assets_end == 90000
    assert saved_data.change_in_net_assets == 10000
    assert saved_data.extraordinary_loss == -100

    