from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_evidence import FinancialEvidence
from app.domain.services.financial_evidence_builder import FinancialEvidenceBuilder


def create_financial_data() -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


def test_build_creates_evidence_for_all_financial_data_fields():

    builder = FinancialEvidenceBuilder()
    financial_data = create_financial_data()

    evidence = builder.build(financial_data)

    assert len(evidence) == 6
    assert [item.metric for item in evidence] == [
        "current_assets",
        "current_liabilities",
        "net_assets_beginning",
        "net_assets_end",
        "change_in_net_assets",
        "extraordinary_loss",
    ]


def test_build_preserves_deterministic_field_order():

    builder = FinancialEvidenceBuilder()
    financial_data = create_financial_data()

    evidence = builder.build(financial_data)

    assert evidence[0].metric == "current_assets"
    assert evidence[1].metric == "current_liabilities"
    assert evidence[2].metric == "net_assets_beginning"
    assert evidence[3].metric == "net_assets_end"
    assert evidence[4].metric == "change_in_net_assets"
    assert evidence[5].metric == "extraordinary_loss"


def test_build_values_match_financial_data():

    builder = FinancialEvidenceBuilder()
    financial_data = create_financial_data()

    evidence = builder.build(financial_data)

    assert evidence[0].value == financial_data.current_assets
    assert evidence[1].value == financial_data.current_liabilities
    assert evidence[2].value == financial_data.net_assets_beginning
    assert evidence[3].value == financial_data.net_assets_end
    assert evidence[4].value == financial_data.change_in_net_assets
    assert evidence[5].value == financial_data.extraordinary_loss


def test_build_uses_default_source():

    builder = FinancialEvidenceBuilder()
    financial_data = create_financial_data()

    evidence = builder.build(financial_data)

    assert all(item.source == "financial_data" for item in evidence)


def test_build_propagates_custom_source_to_all_evidence_items():

    builder = FinancialEvidenceBuilder()
    financial_data = create_financial_data()

    evidence = builder.build(
        financial_data,
        source="annual_report_2024.pdf",
    )

    assert all(
        item.source == "annual_report_2024.pdf"
        for item in evidence
    )
    assert all(isinstance(item, FinancialEvidence) for item in evidence)
