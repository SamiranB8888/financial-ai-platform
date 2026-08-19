from app.application.agent.agent_tool import AgentTool
from app.application.agent.agent_tool_selector import AgentToolSelector


class KeywordAgentToolSelector(AgentToolSelector):

    _INTENT_DEFINITIONS = [
        ("analyze_current_ratio", "current ratio", "current_ratio"),
        ("analyze_net_asset_change", "net asset change", "net_asset_change"),
        ("analyze_net_asset_change", "net assets change", "net_asset_change"),
        ("analyze_percentage_change", "percentage change", "percentage_change"),
        ("analyze_extraordinary_loss", "extraordinary loss", "extraordinary_loss"),
        ("analyze_financial_trend", "trend in net assets", "financial_trend"),
        ("analyze_financial_trend", "net asset trend", "financial_trend"),
        ("analyze_financial_trend", "net assets trend", "financial_trend"),
        (
            "analyze_financial_trend",
            "how have net assets changed",
            "financial_trend",
        ),
        (
            "analyze_financial_trend",
            "how much have net assets grown",
            "financial_trend",
        ),
        (
            "analyze_financial_trend",
            "change in net assets over",
            "financial_trend",
        ),
    ]

    def select(
        self,
        question: str,
        tools: dict[str, AgentTool],
    ) -> list[AgentTool]:

        normalized_question = question.lower()
        intents = self._identify_intents(normalized_question)

        selected_tools = []
        seen_intents = set()

        for tool_name, intent_id in intents:
            if intent_id in seen_intents:
                continue

            seen_intents.add(intent_id)

            if tool_name not in tools:
                raise ValueError(
                    f"No tool registered for financial intent: {intent_id}"
                )

            selected_tools.append(tools[tool_name])

        return selected_tools

    def _identify_intents(self, question: str) -> list[tuple[str, str]]:

        matches = []

        for tool_name, keyword, intent_id in self._INTENT_DEFINITIONS:
            index = self._find_keyword(question, keyword)
            if index == -1:
                continue

            matches.append((index, tool_name, intent_id))

        if not matches:
            raise ValueError(
                f"Unable to identify financial metric from question: {question}"
            )

        matches.sort(key=lambda match: match[0])

        ordered_intents = []
        seen_intents = set()

        for _, tool_name, intent_id in matches:
            if intent_id in seen_intents:
                continue

            seen_intents.add(intent_id)
            ordered_intents.append((tool_name, intent_id))

        return ordered_intents

    def _find_keyword(self, question: str, keyword: str) -> int:

        index = question.find(keyword)
        if index == -1:
            return -1

        end_index = index + len(keyword)
        if end_index < len(question) and question[end_index].isalpha():
            return -1

        return index
