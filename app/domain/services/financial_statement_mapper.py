from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_statement import FinancialStatement


class FinancialStatementMapper:

    _REQUIRED_FIELDS = (
        "current_assets",
        "current_liabilities",
        "net_assets_beginning",
        "net_assets_end",
        "change_in_net_assets",
        "extraordinary_loss",
    )

    def map(self, statement: FinancialStatement) -> FinancialData:

        missing_fields = [
            field
            for field in self._REQUIRED_FIELDS
            if getattr(statement, field) is None
        ]

        if missing_fields:
            raise ValueError(
                "FinancialStatement is missing required fields: "
                f"{', '.join(missing_fields)}"
            )

        return FinancialData(
            current_assets=statement.current_assets,
            current_liabilities=statement.current_liabilities,
            net_assets_beginning=statement.net_assets_beginning,
            net_assets_end=statement.net_assets_end,
            change_in_net_assets=statement.change_in_net_assets,
            extraordinary_loss=statement.extraordinary_loss,
        )
