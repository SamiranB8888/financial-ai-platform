from app.application.agent.agent_tool import AgentTool
from app.application.agent.agent_tool_selector import AgentToolSelector
from app.domain.entities.financial_metric import FinancialMetric


class KeywordAgentToolSelector(AgentToolSelector):

    _INTENT_KEYWORDS = [
        (FinancialMetric.CURRENT_RATIO, "current ratio"),
        (FinancialMetric.NET_ASSET_CHANGE, "net asset change"),
        (FinancialMetric.NET_ASSET_CHANGE, "net assets change"),
        (FinancialMetric.PERCENTAGE_CHANGE, "percentage change"),
        (FinancialMetric.EXTRAORDINARY_LOSS, "extraordinary loss"),
    ]

    _TOOL_NAME_BY_METRIC = {
        FinancialMetric.CURRENT_RATIO: "analyze_current_ratio",
        FinancialMetric.NET_ASSET_CHANGE: "analyze_net_asset_change",
        FinancialMetric.PERCENTAGE_CHANGE: "analyze_percentage_change",
        FinancialMetric.EXTRAORDINARY_LOSS: "analyze_extraordinary_loss",
    }

    def select(
        self,
        question: str,
        tools: dict[str, AgentTool],
    ) -> list[AgentTool]:

        normalized_question = question.lower()
        metrics = self._identify_metrics(normalized_question)

        selected_tools = []
        seen_metrics = set()

        for metric in metrics:
            if metric in seen_metrics:
                continue

            seen_metrics.add(metric)
            tool_name = self._TOOL_NAME_BY_METRIC[metric]

            if tool_name not in tools:
                raise ValueError(
                    f"No tool registered for financial metric: {metric.value}"
                )

            selected_tools.append(tools[tool_name])

        return selected_tools

    def _identify_metrics(self, question: str) -> list[FinancialMetric]:

        matches = []

        for metric, keyword in self._INTENT_KEYWORDS:
            index = question.find(keyword)
            if index == -1:
                continue

            matches.append((index, metric))

        if not matches:
            raise ValueError(
                f"Unable to identify financial metric from question: {question}"
            )

        matches.sort(key=lambda match: match[0])

        ordered_metrics = []
        seen_metrics = set()

        for _, metric in matches:
            if metric in seen_metrics:
                continue

            seen_metrics.add(metric)
            ordered_metrics.append(metric)

        return ordered_metrics
