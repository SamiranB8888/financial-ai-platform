from app.domain.entities.financial_data import FinancialData
from app.domain.repositories.financial_data_repository import FinancialDataRepository


class InMemoryFinancialDataRepository(FinancialDataRepository):

    def __init__(self):
        self._financial_data = FinancialData(
            current_assets=85718,
            current_liabilities=2577,
            net_assets_beginning=0,
            net_assets_end=170984,
            change_in_net_assets=170984,
            extraordinary_loss=0,
        )

    def get_financial_data(self) -> FinancialData:
        return self._financial_data

    def save_financial_data(self, data: FinancialData) -> None:
        self._financial_data = data