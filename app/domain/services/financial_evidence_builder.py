from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_evidence import FinancialEvidence


class FinancialEvidenceBuilder:

    _FIELD_NAMES = (
        "current_assets",
        "current_liabilities",
        "net_assets_beginning",
        "net_assets_end",
        "change_in_net_assets",
        "extraordinary_loss",
    )

    def build(
        self,
        financial_data: FinancialData,
        source: str = "financial_data",
    ) -> list[FinancialEvidence]:

        return [
            FinancialEvidence(
                metric=field_name,
                value=getattr(financial_data, field_name),
                source=source,
            )
            for field_name in self._FIELD_NAMES
        ]
