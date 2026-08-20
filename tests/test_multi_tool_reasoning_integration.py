from app.application.agent.financial_agent import FinancialAgent
from app.application.agent.financial_agent_tools import (
    AnalyzeCurrentRatioTool,
    AnalyzeExtraordinaryLossTool,
    AnalyzeNetAssetChangeTool,
    AnalyzePercentageChangeTool,
)
from app.application.agent.financial_reasoning_prompt_builder import (
    FinancialReasoningPromptBuilder,
)
from app.application.agent.keyword_agent_tool_selector import (
    KeywordAgentToolSelector,
)
from app.domain.entities.financial_data import FinancialData
from app.domain.services.financial_analyzer import FinancialAnalyzer
from app.domain.services.financial_evidence_builder import FinancialEvidenceBuilder
from app.domain.services.financial_result_formatter import (
    FinancialResultFormatter,
)


class CountingLLMClient:

    def __init__(self):
        self.last_prompt = None
        self.generate_call_count = 0

    def generate(self, prompt: str) -> str:
        self.last_prompt = prompt
        self.generate_call_count += 1
        return "Grounded financial explanation."


class CountingFinancialDataRepository:

    def __init__(self, financial_data: FinancialData):
        self.financial_data = financial_data
        self.get_call_count = 0

    def get_financial_data(self):
        self.get_call_count += 1
        return self.financial_data

    def save_financial_data(self, data: FinancialData) -> None:
        self.financial_data = data


def create_financial_data() -> FinancialData:
    return FinancialData(
        current_assets=85718,
        current_liabilities=2577,
        net_assets_beginning=100000,
        net_assets_end=270984,
        change_in_net_assets=170984,
        extraordinary_loss=-3126,
    )


def create_integrated_agent(llm_client, repository):

    analyzer = FinancialAnalyzer()
    formatter = FinancialResultFormatter()
    tools = [
        AnalyzeCurrentRatioTool(analyzer, formatter),
        AnalyzeNetAssetChangeTool(analyzer, formatter),
        AnalyzePercentageChangeTool(analyzer, formatter),
        AnalyzeExtraordinaryLossTool(analyzer, formatter),
    ]

    return FinancialAgent(
        llm_client=llm_client,
        financial_data_repository=repository,
        tools=tools,
        prompt_builder=FinancialReasoningPromptBuilder(),
        tool_selector=KeywordAgentToolSelector(),
        evidence_builder=FinancialEvidenceBuilder(),
    )


def test_two_tool_question_integrates_selection_execution_and_grounded_prompt():

    llm_client = CountingLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_integrated_agent(llm_client, repository)

    answer = agent.run(
        "What is the current ratio and how did net assets change?"
    )

    prompt = llm_client.last_prompt

    assert answer == "Grounded financial explanation."
    assert repository.get_call_count == 1
    assert llm_client.generate_call_count == 1
    assert (
        "User question: what is the current ratio and how did net assets change?"
        in prompt
    )
    assert "Analysis 1:\nMetric: current_ratio" in prompt
    assert "Analysis 2:\nMetric: net_asset_change" in prompt
    assert prompt.index("Analysis 1:") < prompt.index("Analysis 2:")
    assert "- current_assets: 85718" in prompt
    assert "- current_liabilities: 2577" in prompt
    assert "- net_assets_beginning: 100000" in prompt
    assert "- net_assets_end: 270984" in prompt
    assert "- change_in_net_assets: 170984" in prompt
    assert "Current ratio: 33.26" in prompt
    assert "Net asset change: 170984.00" in prompt
    assert "- value: 33.2627" in prompt
    assert "- value: 170984" in prompt
    assert "- extraordinary_loss:" not in prompt
    assert "Use only the financial data and calculation results provided above." in prompt
    assert "Do not invent or estimate any numbers." in prompt
    assert "Do not perform new financial calculations." in prompt
    assert "Address all aspects of the user's question." in prompt


def test_two_tool_question_final_prompt_includes_analyses_and_evidence():

    llm_client = CountingLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_integrated_agent(llm_client, repository)

    agent.run("What is the current ratio and how did net assets change?")

    prompt = llm_client.last_prompt
    financial_data = repository.financial_data
    evidence_builder = FinancialEvidenceBuilder()

    assert "Analysis 1:" in prompt
    assert "Analysis 2:" in prompt
    assert "Evidence / Source Facts:" in prompt
    assert "Instructions:" in prompt
    assert prompt.index("Analysis 1:") < prompt.index("Analysis 2:")
    assert prompt.index("Analysis 2:") < prompt.index("Evidence / Source Facts:")
    assert prompt.index("Evidence / Source Facts:") < prompt.index("Instructions:")
    assert "Current ratio: 33.26" in prompt
    assert "Net asset change: 170984.00" in prompt
    assert prompt.index("Current ratio: 33.26") < prompt.index(
        "Evidence / Source Facts:"
    )
    assert prompt.index("Net asset change: 170984.00") < prompt.index(
        "Evidence / Source Facts:"
    )

    for item in evidence_builder.build(financial_data):
        assert (
            f"- {item.metric} = {item.value} (source: {item.source})"
            in prompt
        )


def test_three_tool_question_integrates_all_analyses_into_final_prompt():

    llm_client = CountingLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_integrated_agent(llm_client, repository)

    agent.run(
        "What is the current ratio, percentage change, and extraordinary loss?"
    )

    prompt = llm_client.last_prompt

    assert repository.get_call_count == 1
    assert llm_client.generate_call_count == 1
    assert prompt.index("Analysis 1:\nMetric: current_ratio") < prompt.index(
        "Analysis 2:\nMetric: percentage_change"
    )
    assert prompt.index("Analysis 2:\nMetric: percentage_change") < prompt.index(
        "Analysis 3:\nMetric: extraordinary_loss"
    )
    assert "Current ratio: 33.26" in prompt
    assert "Percentage change: 170.98%" in prompt
    assert "Extraordinary loss: -3126.00" in prompt
    assert "- value: 33.2627" in prompt
    assert "- value: 170.98" in prompt
    assert "- value: -3126" in prompt
    assert "- current_assets: 85718" in prompt
    assert "- net_assets_beginning: 100000" in prompt
    assert "- extraordinary_loss: -3126" in prompt
    assert "- change_in_net_assets:" not in prompt


def test_single_tool_question_preserves_day_five_prompt_format():

    llm_client = CountingLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_integrated_agent(llm_client, repository)

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt

    assert llm_client.generate_call_count == 1
    assert "User question: what is the current ratio?" in prompt
    assert "Identified financial metric: current_ratio" in prompt
    assert "Analysis 1:" not in prompt
    assert "Deterministic calculation result:\nCurrent ratio: 33.26" in prompt
    assert "- metric: current_ratio" in prompt
    assert "- value: 33.2627" in prompt
    assert "- unit: ratio" in prompt
    assert "Explain the financial result clearly" in prompt
    assert "Do not perform new financial calculations." not in prompt


def test_deterministic_results_come_from_financial_analyzer_not_llm():

    llm_client = CountingLLMClient()
    repository = CountingFinancialDataRepository(create_financial_data())
    agent = create_integrated_agent(llm_client, repository)

    agent.run("What is the percentage change?")

    prompt = llm_client.last_prompt

    assert "Percentage change: 170.98%" in prompt
    assert "- value: 170.98" in prompt
    assert "- unit: percent" in prompt
    assert "Identified financial metric: percentage_change" in prompt
