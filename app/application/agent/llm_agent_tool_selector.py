from app.application.agent.agent_tool import AgentTool
from app.application.agent.agent_tool_selector import AgentToolSelector
from app.infrastructure.llm.llm_client import LLMClient


class LLMAgentToolSelector(AgentToolSelector):

    def __init__(self, llm_client: LLMClient):
        self.llm_client = llm_client

    def select(
        self,
        question: str,
        tools: dict[str, AgentTool],
    ) -> list[AgentTool]:

        prompt = self._build_prompt(question, tools)
        response = self.llm_client.generate(prompt)
        selected_tool_name = response.strip()

        if not selected_tool_name:
            raise ValueError("LLM tool selection returned an empty response")

        if selected_tool_name not in tools:
            raise ValueError(
                f"LLM selected unknown tool: {selected_tool_name}"
            )

        return [tools[selected_tool_name]]

    def _build_prompt(
        self,
        question: str,
        tools: dict[str, AgentTool],
    ) -> str:

        available_tools = "\n\n".join(
            f"- {name}:\n  {tool.description}"
            for name, tool in tools.items()
        )
        allowed_tool_names = "\n".join(tools.keys())

        return (
            "You are selecting a financial analysis tool.\n\n"
            f"User question:\n{question}\n\n"
            "Available tools:\n\n"
            f"{available_tools}\n\n"
            "Instructions:\n"
            "- Select exactly one tool.\n"
            "- Return only the tool name.\n"
            "- Do not explain your choice.\n"
            "- Do not calculate any financial values.\n"
            "- Do not invent a tool name.\n\n"
            "Allowed tool names:\n"
            f"{allowed_tool_names}"
        )
