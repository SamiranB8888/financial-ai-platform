from abc import ABC, abstractmethod

from app.application.agent.agent_tool import AgentTool


class AgentToolSelector(ABC):

    @abstractmethod
    def select(
        self,
        question: str,
        tools: dict[str, AgentTool],
    ) -> list[AgentTool]:
        pass
