from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.domain.entities.financial_analysis_result import (
    FinancialAnalysisResult,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.entities.financial_metric import FinancialMetric
from app.domain.entities.financial_reasoning_context import (
    FinancialReasoningContext,
)
from app.domain.entities.retrieved_chunk import RetrievedChunk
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


def create_context(metric: FinancialMetric) -> FinancialReasoningContext:

    financial_data = create_financial_data()

    if metric == FinancialMetric.CURRENT_RATIO:
        analysis_result = FinancialAnalysisResult(
            metric="current_ratio",
            value=33.2627,
            unit="ratio",
        )
        formatted_result = "Current ratio: 33.26"

    elif metric == FinancialMetric.NET_ASSET_CHANGE:
        analysis_result = FinancialAnalysisResult(
            metric="net_asset_change",
            value=170984,
            unit="currency",
        )
        formatted_result = "Net asset change: 170984.00"

    elif metric == FinancialMetric.PERCENTAGE_CHANGE:
        analysis_result = FinancialAnalysisResult(
            metric="percentage_change",
            value=170.98,
            unit="percent",
        )
        formatted_result = "Percentage change: 170.98%"

    else:
        analysis_result = FinancialAnalysisResult(
            metric="extraordinary_loss",
            value=-3126,
            unit="currency",
        )
        formatted_result = "Extraordinary loss: -3126.00"

    return FinancialReasoningContext(
        question="what is the current ratio?",
        financial_data=financial_data,
        analysis_results=[analysis_result],
        formatted_results=[formatted_result],
    )


def create_context_with_evidence(
    metric: FinancialMetric,
) -> FinancialReasoningContext:

    context = create_context(metric)
    evidence = FinancialEvidenceBuilder().build(context.financial_data)

    return FinancialReasoningContext(
        question=context.question,
        financial_data=context.financial_data,
        analysis_results=context.analysis_results,
        formatted_results=context.formatted_results,
        evidence=evidence,
    )


def test_prompt_includes_user_question_and_metric():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "User question: what is the current ratio?" in prompt
    assert "Identified financial metric: current_ratio" in prompt


def test_prompt_includes_relevant_source_values_for_current_ratio():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "- current_assets: 85718" in prompt
    assert "- current_liabilities: 2577" in prompt


def test_prompt_includes_deterministic_and_structured_results():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "Deterministic calculation result:\nCurrent ratio: 33.26" in prompt
    assert "- metric: current_ratio" in prompt
    assert "- value: 33.2627" in prompt
    assert "- unit: ratio" in prompt


def test_prompt_includes_grounding_instructions():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "Use only the financial data and calculation results provided above." in prompt
    assert "Do not invent or estimate any numbers." in prompt
    assert (
        "Use only the provided financial facts, deterministic analysis "
        "results, and evidence."
    ) in prompt
    assert "Do not estimate missing values." in prompt
    assert "Do not introduce unsupported financial claims." in prompt
    assert (
        "Treat the provided evidence/source information as the supporting "
        "basis for financial facts."
    ) in prompt
    assert "Explain the financial result clearly" in prompt


def test_prompt_is_deterministic_for_same_context():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.NET_ASSET_CHANGE)

    first_prompt = builder.build(context)
    second_prompt = builder.build(context)

    assert first_prompt == second_prompt


def test_prompt_includes_metric_specific_source_values_for_percentage_change():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.PERCENTAGE_CHANGE)

    prompt = builder.build(context)

    assert "- net_assets_beginning: 100000" in prompt
    assert "- net_assets_end: 270984" in prompt
    assert "- change_in_net_assets:" not in prompt


def create_multi_tool_context() -> FinancialReasoningContext:

    return FinancialReasoningContext(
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


def test_multi_tool_prompt_includes_all_results_and_relevant_source_fields():

    builder = FinancialReasoningPromptBuilder()
    context = create_multi_tool_context()

    prompt = builder.build(context)

    assert "User question: what is the current ratio and net asset change?" in prompt
    assert "Analysis 1:\nMetric: current_ratio" in prompt
    assert "Analysis 2:\nMetric: net_asset_change" in prompt
    assert prompt.index("Analysis 1:") < prompt.index("Analysis 2:")
    assert "- current_assets: 85718" in prompt
    assert "- current_liabilities: 2577" in prompt
    assert "- net_assets_beginning: 100000" in prompt
    assert "- net_assets_end: 270984" in prompt
    assert "- change_in_net_assets: 170984" in prompt
    assert "Deterministic calculation result:\nCurrent ratio: 33.26" in prompt
    assert "Deterministic calculation result:\nNet asset change: 170984.00" in prompt
    assert "- metric: current_ratio" in prompt
    assert "- metric: net_asset_change" in prompt
    assert "- extraordinary_loss:" not in prompt
    assert "Use only the financial data and calculation results provided above." in prompt
    assert "Do not invent or estimate any numbers." in prompt
    assert "Do not perform new financial calculations." in prompt
    assert "Explain each financial result clearly." in prompt
    assert "Address all aspects of the user's question." in prompt


def test_prompt_includes_evidence_section_when_evidence_is_present():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "Evidence / Source Facts:" in prompt


def test_prompt_includes_all_supplied_evidence_metrics():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "- current_assets =" in prompt
    assert "- current_liabilities =" in prompt
    assert "- net_assets_beginning =" in prompt
    assert "- net_assets_end =" in prompt
    assert "- change_in_net_assets =" in prompt
    assert "- extraordinary_loss =" in prompt


def test_prompt_includes_evidence_values_and_source():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "- current_assets = 85718 (source: financial_data)" in prompt
    assert "- extraordinary_loss = -3126 (source: financial_data)" in prompt


def test_prompt_preserves_evidence_ordering():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert prompt.index("- current_assets =") < prompt.index(
        "- current_liabilities ="
    )
    assert prompt.index("- current_liabilities =") < prompt.index(
        "- net_assets_beginning ="
    )
    assert prompt.index("- net_assets_beginning =") < prompt.index(
        "- net_assets_end ="
    )
    assert prompt.index("- net_assets_end =") < prompt.index(
        "- change_in_net_assets ="
    )
    assert prompt.index("- change_in_net_assets =") < prompt.index(
        "- extraordinary_loss ="
    )


def test_prompt_omits_evidence_section_when_evidence_is_empty():

    builder = FinancialReasoningPromptBuilder()
    context = create_context(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "Evidence / Source Facts:" not in prompt
    assert "(source: financial_data)" not in prompt


def test_multi_tool_prompt_includes_evidence_section_when_evidence_is_present():

    builder = FinancialReasoningPromptBuilder()
    context = create_multi_tool_context()
    context = FinancialReasoningContext(
        question=context.question,
        financial_data=context.financial_data,
        analysis_results=context.analysis_results,
        formatted_results=context.formatted_results,
        evidence=FinancialEvidenceBuilder().build(context.financial_data),
    )

    prompt = builder.build(context)

    assert "Evidence / Source Facts:" in prompt
    assert "- current_assets = 85718 (source: financial_data)" in prompt
    assert prompt.index("Analysis 2:") < prompt.index("Evidence / Source Facts:")
    assert prompt.index("Evidence / Source Facts:") < prompt.index("Instructions:")


def test_multi_tool_prompt_is_deterministic_for_same_context():

    builder = FinancialReasoningPromptBuilder()
    context = create_multi_tool_context()

    first_prompt = builder.build(context)
    second_prompt = builder.build(context)

    assert first_prompt == second_prompt


def test_multi_tool_prompt_preserves_three_analysis_order():

    builder = FinancialReasoningPromptBuilder()
    context = FinancialReasoningContext(
        question=(
            "what is the current ratio, percentage change, "
            "and extraordinary loss?"
        ),
        financial_data=create_financial_data(),
        analysis_results=[
            FinancialAnalysisResult(
                metric="current_ratio",
                value=33.2627,
                unit="ratio",
            ),
            FinancialAnalysisResult(
                metric="percentage_change",
                value=170.98,
                unit="percent",
            ),
            FinancialAnalysisResult(
                metric="extraordinary_loss",
                value=-3126,
                unit="currency",
            ),
        ],
        formatted_results=[
            "Current ratio: 33.26",
            "Percentage change: 170.98%",
            "Extraordinary loss: -3126.00",
        ],
    )

    prompt = builder.build(context)

    assert prompt.index("Analysis 1:\nMetric: current_ratio") < prompt.index(
        "Analysis 2:\nMetric: percentage_change"
    )
    assert prompt.index("Analysis 2:\nMetric: percentage_change") < prompt.index(
        "Analysis 3:\nMetric: extraordinary_loss"
    )
    assert "- current_assets: 85718" in prompt
    assert "- net_assets_beginning: 100000" in prompt
    assert "- extraordinary_loss: -3126" in prompt
    assert "- change_in_net_assets:" not in prompt
    assert "- current_liabilities: 2577" in prompt


def test_prompt_includes_retrieved_document_section_when_chunks_present():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)
    context = FinancialReasoningContext(
        question=context.question,
        financial_data=context.financial_data,
        analysis_results=context.analysis_results,
        formatted_results=context.formatted_results,
        evidence=context.evidence,
        retrieved_chunks=[
            RetrievedChunk(
                chunk_id="source-1:1:0",
                source_id="source-1",
                page_number=1,
                text="current_assets: 120000",
                similarity=0.95,
            )
        ],
    )

    prompt = builder.build(context)

    assert "Retrieved Document Excerpts:" in prompt
    assert (
        "- chunk_id: source-1:1:0 | page: 1 | similarity: 0.95"
        in prompt
    )
    assert "  current_assets: 120000" in prompt
    assert prompt.index("Evidence / Source Facts:") < prompt.index(
        "Retrieved Document Excerpts:"
    )
    assert prompt.index("Retrieved Document Excerpts:") < prompt.index(
        "Instructions:"
    )


def test_prompt_omits_retrieved_document_section_when_chunks_empty():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)

    prompt = builder.build(context)

    assert "Retrieved Document Excerpts:" not in prompt


def test_prompt_preserves_retrieved_chunk_order():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)
    context = FinancialReasoningContext(
        question=context.question,
        financial_data=context.financial_data,
        analysis_results=context.analysis_results,
        formatted_results=context.formatted_results,
        evidence=context.evidence,
        retrieved_chunks=[
            RetrievedChunk(
                chunk_id="source-1:1:0",
                source_id="source-1",
                page_number=1,
                text="first excerpt",
                similarity=0.95,
            ),
            RetrievedChunk(
                chunk_id="source-1:1:1",
                source_id="source-1",
                page_number=1,
                text="second excerpt",
                similarity=0.85,
            ),
        ],
    )

    prompt = builder.build(context)

    assert prompt.index("first excerpt") < prompt.index("second excerpt")


def test_prompt_includes_retrieved_document_instruction_lines():

    builder = FinancialReasoningPromptBuilder()
    context = create_context_with_evidence(FinancialMetric.CURRENT_RATIO)
    context = FinancialReasoningContext(
        question=context.question,
        financial_data=context.financial_data,
        analysis_results=context.analysis_results,
        formatted_results=context.formatted_results,
        evidence=context.evidence,
        retrieved_chunks=[
            RetrievedChunk(
                chunk_id="source-1:1:0",
                source_id="source-1",
                page_number=1,
                text="current_assets: 120000",
                similarity=0.95,
            )
        ],
    )

    prompt = builder.build(context)

    assert (
        "Use retrieved document excerpts as supplementary context when relevant."
        in prompt
    )
    assert (
        "Financial numbers must still come from deterministic analysis "
        "results and evidence."
        in prompt
    )
    assert (
        "Do not invent document content beyond the retrieved excerpts "
        "shown above."
        in prompt
    )
