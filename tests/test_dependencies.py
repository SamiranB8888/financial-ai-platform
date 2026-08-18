from app.dependencies.agent import (
    financial_data_repository,
    get_ask_question_use_case,
)
from app.dependencies.documents import get_ingest_document_use_case


def test_use_cases_share_same_repository_instance():

    ask_use_case = get_ask_question_use_case()
    ingest_use_case = get_ingest_document_use_case()

    assert (
        ask_use_case.financial_data_repository
        is ingest_use_case.financial_data_repository
    )
    assert ask_use_case.financial_data_repository is financial_data_repository


def test_ingested_data_is_visible_to_ask_question_use_case():

    ingest_use_case = get_ingest_document_use_case()
    ask_use_case = get_ask_question_use_case()

    ingest_use_case.execute(b"sample document content")

    financial_data = ask_use_case.financial_data_repository.get_financial_data()

    assert financial_data.current_assets == 85718
    assert financial_data.current_liabilities == 2577
    assert financial_data.net_assets_beginning == 100000
    assert financial_data.net_assets_end == 270984
    assert financial_data.change_in_net_assets == 170984
    assert financial_data.extraordinary_loss == -3126
