
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from modules.research import research_workflow


@pytest.fixture
def mock_research_generator():
    generator = Mock()
    generator.generate_research.return_value = (
        "Terk edilmiş şehirler hakkında kapsamlı araştırma."
    )
    return generator


@pytest.fixture
def mock_research_service(monkeypatch):
    service = Mock()

    service.create_research.return_value = SimpleNamespace(
        id="research-123",
        project_id="project-123",
        title="Dünyanın Terk Edilmiş Şehirleri",
        content="Terk edilmiş şehirler hakkında kapsamlı araştırma.",
    )

    monkeypatch.setattr(
        research_workflow,
        "ResearchService",
        lambda db: service,
    )

    return service


@pytest.fixture
def mock_search_provider():
    provider = Mock()

    provider.search.return_value = [
        SimpleNamespace(
            title="Abandoned Cities Around the World",
            url="https://example.com/abandoned-cities",
            snippet="An article about abandoned cities.",
        ),
        SimpleNamespace(
            title="The History of Ghost Towns",
            url="https://example.org/ghost-towns",
            snippet="Historical information about ghost towns.",
        ),
    ]

    return provider


def create_workflow(
    generator,
    service,
    search_provider=None,
):
    return research_workflow.ResearchWorkflow(
        db=Mock(),
        generator=generator,
        search_provider=search_provider,
    )


def test_generate_and_save_research_success(
    mock_research_generator,
    mock_research_service,
    mock_search_provider,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
        mock_search_provider,
    )

    result = workflow.generate_and_save_research(
        project_id="project-123",
        topic="Dünyanın Terk Edilmiş Şehirleri",
        language="tr",
    )

    mock_research_generator.generate_research.assert_called_once_with(
        topic="Dünyanın Terk Edilmiş Şehirleri",
        language="tr",
    )

    mock_research_service.create_research.assert_called_once_with(
        project_id="project-123",
        title="Dünyanın Terk Edilmiş Şehirleri",
        content="Terk edilmiş şehirler hakkında kapsamlı araştırma.",
    )

    mock_search_provider.search.assert_called_once_with(
        query="Dünyanın Terk Edilmiş Şehirleri",
        max_results=5,
    )

    assert mock_research_service.add_source.call_count == 2
    assert result.id == "research-123"


def test_sources_are_attached_to_research(
    mock_research_generator,
    mock_research_service,
    mock_search_provider,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
        mock_search_provider,
    )

    workflow.generate_and_save_research(
        project_id="project-123",
        topic="Terk edilmiş şehirler",
    )

    mock_research_service.add_source.assert_any_call(
        research_id="research-123",
        title="Abandoned Cities Around the World",
        url="https://example.com/abandoned-cities",
        source_type="web",
        description="An article about abandoned cities.",
    )

    mock_research_service.add_source.assert_any_call(
        research_id="research-123",
        title="The History of Ghost Towns",
        url="https://example.org/ghost-towns",
        source_type="web",
        description="Historical information about ghost towns.",
    )


def test_generate_and_save_research_rejects_empty_project_id(
    mock_research_generator,
    mock_research_service,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
    )

    with pytest.raises(ValueError):
        workflow.generate_and_save_research(
            project_id=" ",
            topic="Test konusu",
        )

    mock_research_generator.generate_research.assert_not_called()
    mock_research_service.create_research.assert_not_called()


def test_generate_and_save_research_rejects_empty_topic(
    mock_research_generator,
    mock_research_service,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
    )

    with pytest.raises(ValueError):
        workflow.generate_and_save_research(
            project_id="project-123",
            topic=" ",
        )

    mock_research_generator.generate_research.assert_not_called()


def test_generate_and_save_research_rejects_invalid_language(
    mock_research_generator,
    mock_research_service,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
    )

    with pytest.raises(ValueError):
        workflow.generate_and_save_research(
            project_id="project-123",
            topic="Test konusu",
            language="de",
        )

    mock_research_generator.generate_research.assert_not_called()


def test_generate_and_save_research_rejects_empty_response(
    mock_research_generator,
    mock_research_service,
):
    mock_research_generator.generate_research.return_value = " "

    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
    )

    with pytest.raises(RuntimeError):
        workflow.generate_and_save_research(
            project_id="project-123",
            topic="Test konusu",
        )

    mock_research_service.create_research.assert_not_called()


def test_generate_and_save_research_trims_inputs(
    mock_research_generator,
    mock_research_service,
    mock_search_provider,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
        mock_search_provider,
    )

    workflow.generate_and_save_research(
        project_id=" project-123 ",
        topic=" Test konusu ",
        language="tr",
    )

    mock_research_service.create_research.assert_called_once_with(
        project_id="project-123",
        title="Test konusu",
        content="Terk edilmiş şehirler hakkında kapsamlı araştırma.",
    )

    mock_search_provider.search.assert_called_once_with(
        query="Test konusu",
        max_results=5,
    )


@pytest.mark.parametrize(
    "max_sources",
    [0, 21, -1, 1.5, True],
)
def test_generate_and_save_research_rejects_invalid_max_sources(
    mock_research_generator,
    mock_research_service,
    max_sources,
):
    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
    )

    with pytest.raises(ValueError):
        workflow.generate_and_save_research(
            project_id="project-123",
            topic="Test konusu",
            max_sources=max_sources,
        )

    mock_research_generator.generate_research.assert_not_called()


def test_research_is_saved_when_search_fails(
    mock_research_generator,
    mock_research_service,
):
    failed_provider = Mock()
    failed_provider.search.side_effect = RuntimeError(
        "Search service unavailable"
    )

    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
        failed_provider,
    )

    result = workflow.generate_and_save_research(
        project_id="project-123",
        topic="Test konusu",
    )

    assert result.id == "research-123"
    mock_research_service.create_research.assert_called_once()


def test_research_continues_when_one_source_fails(
    mock_research_generator,
    mock_research_service,
    mock_search_provider,
):
    mock_research_service.add_source.side_effect = [
        RuntimeError("Invalid source"),
        None,
    ]

    workflow = create_workflow(
        mock_research_generator,
        mock_research_service,
        mock_search_provider,
    )

    result = workflow.generate_and_save_research(
        project_id="project-123",
        topic="Test konusu",
    )

    assert result.id == "research-123"
    assert mock_research_service.add_source.call_count == 2
