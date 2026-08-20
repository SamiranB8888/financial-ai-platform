from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_evidence import FinancialEvidence
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)


def create_financial_data() -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


def test_context_represents_multiple_tool_results_in_order():

    context = FinancialReasoningContext(
        question="what is the current ratio and net asset change?",
        financial_data=create_financial_data(),
        analysis_results=[
            FinancialAnalysisResult(
                metric="current_ratio",
                value=33.2627,
                unit="ratio",
            ),
            FinancialAnalysisResult(
                metric="net_asset_change",
                value=170984,
                unit="currency",
            ),
        ],
        formatted_results=[
            "Current ratio: 33.26",
            "Net asset change: 170984.00",
        ],
    )

    assert [
        result.metric for result in context.analysis_results
    ] == ["current_ratio", "net_asset_change"]
    assert context.formatted_results == [
        "Current ratio: 33.26",
        "Net asset change: 170984.00",
    ]


def test_context_stores_financial_evidence():

    evidence = [
        FinancialEvidence(
            metric="net_assets_end",
            value=270984.0,
            source="annual_report_2024.pdf",
        ),
        FinancialEvidence(
            metric="current_assets",
            value=85718.0,
            source="balance_sheet",
        ),
    ]

    context = FinancialReasoningContext(
        question="what evidence supports the net assets value?",
        financial_data=create_financial_data(),
        analysis_results=[],
        formatted_results=[],
        evidence=evidence,
    )

    assert context.evidence == evidence
    assert context.evidence[0].metric == "net_assets_end"
    assert context.evidence[0].value == 270984.0
    assert context.evidence[0].source == "annual_report_2024.pdf"
    assert context.evidence[1].metric == "current_assets"


def test_context_defaults_evidence_to_empty_list():

    context = FinancialReasoningContext(
        question="what is the current ratio?",
        financial_data=create_financial_data(),
        analysis_results=[
            FinancialAnalysisResult(
                metric="current_ratio",
                value=33.2627,
                unit="ratio",
            ),
        ],
        formatted_results=["Current ratio: 33.26"],
    )

    assert context.evidence == []


def test_context_defaults_retrieved_chunks_to_empty_list():

    context = FinancialReasoningContext(
        question="what is the current ratio?",
        financial_data=create_financial_data(),
        analysis_results=[
            FinancialAnalysisResult(
                metric="current_ratio",
                value=33.2627,
                unit="ratio",
            ),
        ],
        formatted_results=["Current ratio: 33.26"],
    )

    assert context.retrieved_chunks == []
