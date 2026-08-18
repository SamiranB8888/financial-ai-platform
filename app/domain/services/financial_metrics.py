from app.domain.entities.financial_data import FinancialData


class FinancialMetrics:
    def __init__(self, financial_data: FinancialData):
        self.financial_data = financial_data

    def current_ratio(self) -> float:
        if self.financial_data.current_liabilities == 0:
            raise ValueError("Current liabilities cannot be zero.")

        return (
            self.financial_data.current_assets
            / self.financial_data.current_liabilities
        )

    def net_asset_change(self) -> float:
        return (
            self.financial_data.net_assets_end
            - self.financial_data.net_assets_beginning
        )

    def net_asset_change_percentage(self) -> float:
        if self.financial_data.net_assets_beginning == 0:
            raise ValueError("Beginning net assets cannot be zero.")

        return (
            self.net_asset_change()
            / self.financial_data.net_assets_beginning
        ) * 100