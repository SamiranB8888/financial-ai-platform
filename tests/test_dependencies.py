from app.dependencies.agent import (
    financial_data_repository,
    get_ask_question_use_case,
)
from app.dependencies.documents import get_ingest_document_use_case
from tests.document_test_data import (
    VALID_FINANCIAL_DOCUMENT,
    expected_financial_data,
)


def test_use_cases_share_same_repository_instance():

    ask_use_case = get_ask_question_use_case()
    ingest_use_case = get_ingest_document_use_case()

    assert (
        ask_use_case.financial_agent.financial_data_repository
        is ingest_use_case.financial_data_repository
    )
    assert (
        ask_use_case.financial_agent.financial_data_repository
        is financial_data_repository
    )


def test_ingested_data_is_visible_to_ask_question_use_case():

    ingest_use_case = get_ingest_document_use_case()
    ask_use_case = get_ask_question_use_case()

    ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    financial_data = (
        ask_use_case.financial_agent.financial_data_repository.get_financial_data()
    )
    expected = expected_financial_data()

    assert financial_data.current_assets == expected["current_assets"]
    assert financial_data.current_liabilities == expected["current_liabilities"]
    assert financial_data.net_assets_beginning == expected["net_assets_beginning"]
    assert financial_data.net_assets_end == expected["net_assets_end"]
    assert financial_data.change_in_net_assets == expected["change_in_net_assets"]
    assert financial_data.extraordinary_loss == expected["extraordinary_loss"]

