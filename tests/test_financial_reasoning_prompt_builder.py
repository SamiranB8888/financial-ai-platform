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
