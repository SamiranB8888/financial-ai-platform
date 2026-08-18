from app.domain.entities.financial_statement import FinancialStatement
from app.infrastructure.parsers.document_parser import DocumentParser


class TextDocumentParser(DocumentParser):

    _FIELD_NAMES = (
        "revenue",
        "current_assets",
        "current_liabilities",
        "net_assets_beginning",
        "net_assets_end",
        "change_in_net_assets",
        "extraordinary_loss",
    )

    _REQUIRED_FIELDS = (
        "current_assets",
        "current_liabilities",
        "net_assets_beginning",
        "net_assets_end",
        "change_in_net_assets",
        "extraordinary_loss",
    )

    def parse(self, content: bytes) -> FinancialStatement:

        if not content or not content.strip():
            raise ValueError("Document content cannot be empty.")

        text = content.decode("utf-8")
        values: dict[str, float] = {}

        for line_number, raw_line in enumerate(text.splitlines(), start=1):
            line = raw_line.strip()

            if not line:
                continue

            if ":" not in line:
                raise ValueError(
                    f"Invalid line format at line {line_number}: {raw_line}"
                )

            field_name, raw_value = line.split(":", 1)
            field_name = field_name.strip().lower()
            raw_value = raw_value.strip()

            if field_name not in self._FIELD_NAMES:
                raise ValueError(
                    f"Unsupported field at line {line_number}: {field_name}"
                )

            if not raw_value:
                raise ValueError(
                    f"Missing value for field at line {line_number}: "
                    f"{field_name}"
                )

            try:
                values[field_name] = float(raw_value)
            except ValueError as exc:
                raise ValueError(
                    f"Invalid numeric value at line {line_number}: "
                    f"{raw_value}"
                ) from exc

        missing_fields = [
            field
            for field in self._REQUIRED_FIELDS
            if field not in values
        ]

        if missing_fields:
            raise ValueError(
                "Document is missing required fields: "
                f"{', '.join(missing_fields)}"
            )

        return FinancialStatement(
            revenue=values.get("revenue"),
            current_assets=values["current_assets"],
            current_liabilities=values["current_liabilities"],
            net_assets_beginning=values["net_assets_beginning"],
            net_assets_end=values["net_assets_end"],
            change_in_net_assets=values["change_in_net_assets"],
            extraordinary_loss=values["extraordinary_loss"],
        )
