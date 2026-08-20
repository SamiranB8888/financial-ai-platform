from tests.document_pipeline_helpers import (
    create_isolated_document_pipeline,
    source_id_for_content,
)
from tests.document_test_data import VALID_FINANCIAL_DOCUMENT
from tests.test_financial_agent import (
    CapturingPromptBuilder,
    FakeLLMClient,
    assert_evidence_section_has_no_fake_provenance,
    assert_prompt_contains_expected_evidence_lines,
    assert_prompt_contains_full_grounding_contract,
    create_financial_agent,
    create_financial_data,
    extract_evidence_section,
)


def test_single_tool_prompt_section_order_with_retrieved_document_context():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(
        VALID_FINANCIAL_DOCUMENT,
        filename="statement.txt",
        content_type="text/plain",
    )

    llm_client = FakeLLMClient()
    prompt_builder = CapturingPromptBuilder()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        prompt_builder=prompt_builder,
        document_context_retriever=pipeline.document_context_retriever,
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt

    assert "Identified financial metric: current_ratio" in prompt
    assert "Evidence / Source Facts:" in prompt
    assert "Retrieved Document Excerpts:" in prompt
    assert "Instructions:" in prompt
    assert prompt.index("Identified financial metric: current_ratio") < prompt.index(
        "Evidence / Source Facts:"
    )
    assert prompt.index("Evidence / Source Facts:") < prompt.index(
        "Retrieved Document Excerpts:"
    )
    assert prompt.index("Retrieved Document Excerpts:") < prompt.index(
        "Instructions:"
    )
    assert f"- chunk_id: {source_id}:1:0" in prompt
    assert prompt_builder.last_context.retrieved_chunks


def test_multi_tool_prompt_section_order_with_retrieved_document_context():

    pipeline = create_isolated_document_pipeline()

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        document_context_retriever=pipeline.document_context_retriever,
    )

    agent.run(
        "What is the current ratio and how much did net assets change?"
    )

    prompt = llm_client.last_prompt

    assert "Analysis 1:" in prompt
    assert "Analysis 2:" in prompt
    assert "Evidence / Source Facts:" in prompt
    assert "Retrieved Document Excerpts:" in prompt
    assert "Instructions:" in prompt
    assert prompt.index("Analysis 1:") < prompt.index("Analysis 2:")
    assert prompt.index("Analysis 2:") < prompt.index("Evidence / Source Facts:")
    assert prompt.index("Evidence / Source Facts:") < prompt.index(
        "Retrieved Document Excerpts:"
    )
    assert prompt.index("Retrieved Document Excerpts:") < prompt.index(
        "Instructions:"
    )


def test_combined_financial_analysis_and_retrieved_document_context_in_prompt():

    pipeline = create_isolated_document_pipeline()
    source_id = source_id_for_content(VALID_FINANCIAL_DOCUMENT)

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    llm_client = FakeLLMClient()
    prompt_builder = CapturingPromptBuilder()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        prompt_builder=prompt_builder,
        document_context_retriever=pipeline.document_context_retriever,
    )

    agent.run(
        "What is the current ratio and what does the uploaded document say "
        "about current assets?"
    )

    prompt = llm_client.last_prompt
    financial_data = pipeline.financial_data_repository.get_financial_data()

    assert "Identified financial metric: current_ratio" in prompt
    assert "Current ratio:" in prompt
    assert_prompt_contains_expected_evidence_lines(prompt, financial_data)
    assert "Retrieved Document Excerpts:" in prompt
    assert "current_assets: 120000" in prompt
    assert f"- chunk_id: {source_id}:" in prompt
    assert (
        "Use retrieved document excerpts as supplementary context when relevant."
        in prompt
    )
    assert prompt_builder.last_context.evidence
    assert prompt_builder.last_context.retrieved_chunks
    assert prompt_builder.last_context.analysis_results


def test_no_document_ingested_agent_still_runs_without_retrieval_section():

    pipeline = create_isolated_document_pipeline()
    financial_data = create_financial_data()

    llm_client = FakeLLMClient()
    prompt_builder = CapturingPromptBuilder()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        prompt_builder=prompt_builder,
        document_context_retriever=pipeline.document_context_retriever,
    )

    pipeline.financial_data_repository.save_financial_data(financial_data)

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt

    assert prompt_builder.last_context.retrieved_chunks == []
    assert "Retrieved Document Excerpts:" not in prompt
    assert "Identified financial metric: current_ratio" in prompt
    assert_prompt_contains_expected_evidence_lines(prompt, financial_data)
    assert_evidence_section_has_no_fake_provenance(prompt)


def test_prompt_grounding_contract_with_retrieved_document_context():

    pipeline = create_isolated_document_pipeline()

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        document_context_retriever=pipeline.document_context_retriever,
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt

    assert_prompt_contains_full_grounding_contract(prompt)
    assert (
        "Use retrieved document excerpts as supplementary context when relevant."
        in prompt
    )
    assert (
        "Financial numbers must still come from deterministic analysis "
        "results and evidence."
        in prompt
    )
    assert (
        "Do not invent document content beyond the retrieved excerpts "
        "shown above."
        in prompt
    )
    assert "Do not invent or estimate any numbers." in prompt
    assert "Do not estimate missing values." in prompt


def test_evidence_section_remains_separate_from_retrieved_document_excerpts():

    pipeline = create_isolated_document_pipeline()

    pipeline.ingest_use_case.execute(VALID_FINANCIAL_DOCUMENT)

    llm_client = FakeLLMClient()
    agent = create_financial_agent(
        llm_client,
        pipeline.financial_data_repository,
        document_context_retriever=pipeline.document_context_retriever,
    )

    agent.run("What is the current ratio?")

    prompt = llm_client.last_prompt
    evidence_section = extract_evidence_section(prompt)

    assert "Retrieved Document Excerpts:" not in evidence_section
    assert_evidence_section_has_no_fake_provenance(prompt)
