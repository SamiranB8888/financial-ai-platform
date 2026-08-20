from dataclasses import FrozenInstanceError

import pytest

from app.domain.entities.financial_evidence import FinancialEvidence


def test_financial_evidence_stores_metric_value_and_source():

    evidence = FinancialEvidence(
        metric="net_assets_end",
        value=270984.0,
        source="annual_report_2024.pdf",
    )

    assert evidence.metric == "net_assets_end"
    assert evidence.value == 270984.0
    assert evidence.source == "annual_report_2024.pdf"


def test_financial_evidence_is_immutable():

    evidence = FinancialEvidence(
        metric="current_ratio",
        value=33.2627,
        source="balance_sheet",
    )

    with pytest.raises(FrozenInstanceError):
        evidence.metric = "other"
