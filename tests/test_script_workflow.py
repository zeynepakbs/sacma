
from types import SimpleNamespace
from unittest.mock import Mock

import pytest

from database.models.script import ScriptLanguage, ScriptLengthType
from modules.script_generator import script_workflow


@pytest.fixture
def sample_research():
    return SimpleNamespace(
        id="research-123",
        project_id="project-123",
        title="İlginç Tarihi Olaylar",
        content="Tarihi olaylar hakkında araştırma içeriği.",
        sources=[],
    )


@pytest.fixture
def mock_generator():
    generator = Mock()
    generator.generate_script.return_value = (
        "Bu dünyada yaşanmış oldukça ilginç bir olay..."
    )
    return generator


@pytest.fixture
def workflow_dependencies(monkeypatch, sample_research):
    repository = Mock()
    repository.get_research_by_id.return_value = sample_research

    service = Mock()
    service.create_script.return_value = SimpleNamespace(
        id="script-123",
        project_id="project-123",
        title="İlginç Tarihi Olaylar",
        content="Bu dünyada yaşanmış oldukça ilginç bir olay...",
    )

    monkeypatch.setattr(
        script_workflow,
        "ResearchRepository",
        lambda db: repository,
    )

    monkeypatch.setattr(
        script_workflow,
        "ScriptService",
        lambda db: service,
    )

    return repository, service


def test_generate_and_save_script_success(
    mock_generator,
    workflow_dependencies,
    sample_research,
):
    repository, service = workflow_dependencies

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    result = workflow.generate_and_save_script(
        research_id="research-123",
        language=ScriptLanguage.TURKISH,
        length_type=ScriptLengthType.SHORT,
    )

    repository.get_research_by_id.assert_called_once_with("research-123")

    mock_generator.generate_script.assert_called_once_with(
        research=sample_research,
        language=ScriptLanguage.TURKISH,
        length_type=ScriptLengthType.SHORT,
    )

    service.create_script.assert_called_once_with(
        project_id="project-123",
        title="İlginç Tarihi Olaylar",
        content="Bu dünyada yaşanmış oldukça ilginç bir olay...",
        language=ScriptLanguage.TURKISH,
        length_type=ScriptLengthType.SHORT,
    )

    assert result.id == "script-123"


def test_generate_and_save_script_with_custom_title(
    mock_generator,
    workflow_dependencies,
):
    _, service = workflow_dependencies

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    workflow.generate_and_save_script(
        research_id="research-123",
        title="Özel Senaryo Başlığı",
    )

    assert service.create_script.call_args.kwargs["title"] == (
        "Özel Senaryo Başlığı"
    )


def test_generate_and_save_script_rejects_empty_research_id(
    mock_generator,
    workflow_dependencies,
):
    repository, _ = workflow_dependencies

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    with pytest.raises(ValueError):
        workflow.generate_and_save_script(research_id=" ")

    repository.get_research_by_id.assert_not_called()
    mock_generator.generate_script.assert_not_called()


def test_generate_and_save_script_rejects_missing_research(
    mock_generator,
    workflow_dependencies,
):
    repository, service = workflow_dependencies
    repository.get_research_by_id.return_value = None

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    with pytest.raises(ValueError, match="Research record not found"):
        workflow.generate_and_save_script(
            research_id="missing-research"
        )

    mock_generator.generate_script.assert_not_called()
    service.create_script.assert_not_called()


def test_generate_and_save_script_rejects_empty_generated_content(
    mock_generator,
    workflow_dependencies,
):
    _, service = workflow_dependencies
    mock_generator.generate_script.return_value = " "

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    with pytest.raises(RuntimeError, match="Generated script is empty"):
        workflow.generate_and_save_script(
            research_id="research-123"
        )

    service.create_script.assert_not_called()


def test_generate_and_save_script_rejects_invalid_language(
    mock_generator,
    workflow_dependencies,
):
    repository, _ = workflow_dependencies

    workflow = script_workflow.ScriptWorkflow(
        db=Mock(),
        generator=mock_generator,
    )

    with pytest.raises(ValueError, match="Invalid script language"):
        workflow.generate_and_save_script(
            research_id="research-123",
            language="de",
        )

    repository.get_research_by_id.assert_not_called()
    mock_generator.generate_script.assert_not_called()
