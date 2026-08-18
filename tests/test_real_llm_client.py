from app.infrastructure.llm.real_llm_client import RealLLMClient


def test_real_llm_generates_response():

    llm_client = RealLLMClient()

    response = llm_client.generate(
        "Answer in one short sentence: What is a current ratio?"
    )

    assert response is not None
    assert isinstance(response, str)
    assert len(response.strip()) > 0

    