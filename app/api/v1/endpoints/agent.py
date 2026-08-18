from fastapi import APIRouter, Depends

from app.application.agent.ask_question import AskQuestionUseCase
from app.dependencies.agent import get_ask_question_use_case
from app.schemas.agent import (
    AgentQuestionRequest,
    AgentQuestionResponse,
)


router = APIRouter()


@router.post(
    "/ask",
    response_model=AgentQuestionResponse,
)
def ask_question(
    request: AgentQuestionRequest,
    use_case: AskQuestionUseCase = Depends(
        get_ask_question_use_case
    ),
):

    answer = use_case.execute(
        request.question
    )

    return {
        "question": request.question,
        "answer": answer,
    }