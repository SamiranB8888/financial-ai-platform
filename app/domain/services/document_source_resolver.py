from abc import ABC, abstractmethod


class DocumentSourceResolver(ABC):

    @abstractmethod
    def resolve_active_source_id(self) -> str | None:
        pass
