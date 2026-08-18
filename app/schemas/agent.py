from pydantic import BaseModel, Field


class AgentQuestionRequest(BaseModel):
    question: str = Field(
        ...,
        min_length=3,
        description="Financial question asked by the user",
    )


class AgentQuestionResponse(BaseModel):
    question: str
    answer: str