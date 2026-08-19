from app.application.agent.agent_tool import AgentTool
from app.application.agent.agent_tool_selector import AgentToolSelector
from app.domain.entities.financial_metric import FinancialMetric
from app.domain.services.question_metric_mapper import QuestionMetricMapper


class KeywordAgentToolSelector(AgentToolSelector):

    _TOOL_NAME_BY_METRIC = {
        FinancialMetric.CURRENT_RATIO: "analyze_current_ratio",
        FinancialMetric.NET_ASSET_CHANGE: "analyze_net_asset_change",
        FinancialMetric.PERCENTAGE_CHANGE: "analyze_percentage_change",
        FinancialMetric.EXTRAORDINARY_LOSS: "analyze_extraordinary_loss",
    }

    def __init__(self, metric_mapper: QuestionMetricMapper):
        self._metric_mapper = metric_mapper

    def select(self, question: str, tools: dict[str, AgentTool]) -> AgentTool:

        metric = self._metric_mapper.map(question)
        tool_name = self._TOOL_NAME_BY_METRIC[metric]

        if tool_name not in tools:
            raise ValueError(
                f"No tool registered for financial metric: {metric.value}"
            )

        return tools[tool_name]
