
import pytest
from unittest.mock import MagicMock

from modules.topic_generator.topic_workflow import TopicWorkflow


@pytest.fixture
def mock_db():
    return MagicMock()


@pytest.fixture
def mock_generator():
    return MagicMock()


@pytest.fixture
def workflow(mock_db, mock_generator):
    return TopicWorkflow(
        db=mock_db,
        generator=mock_generator,
    )


def test_generate_topics_success(workflow, mock_generator):
    mock_generator.generate_topics.return_value = "Konu önerileri"

    result = workflow.generate_topics()

    assert result == "Konu önerileri"
    mock_generator.generate_topics.assert_called_once_with(
        language="tr",
        count=10,
    )


def test_generate_topics_with_custom_settings(workflow, mock_generator):
    mock_generator.generate_topics.return_value = "Topic suggestions"

    result = workflow.generate_topics(
        language="en",
        count=5,
    )

    assert result == "Topic suggestions"
    mock_generator.generate_topics.assert_called_once_with(
        language="en",
        count=5,
    )


def test_create_project_from_topic(workflow):
    workflow.service.create_project_from_topic = MagicMock(
        return_value="created_project"
    )

    result = workflow.create_project_from_topic(
        title="Uzayda yaşam",
        description="Bilimsel araştırma",
    )

    assert result == "created_project"
    workflow.service.create_project_from_topic.assert_called_once_with(
        title="Uzayda yaşam",
        description="Bilimsel araştırma",
        language="tr",
        script_length="short",
    )


def test_create_project_with_custom_settings(workflow):
    workflow.service.create_project_from_topic = MagicMock(
        return_value="created_project"
    )

    workflow.create_project_from_topic(
        title="Artificial Intelligence",
        language="en",
        script_length="long",
    )

    workflow.service.create_project_from_topic.assert_called_once_with(
        title="Artificial Intelligence",
        description=None,
        language="en",
        script_length="long",
    )


def test_generate_topics_propagates_errors(workflow, mock_generator):
    mock_generator.generate_topics.side_effect = ValueError(
        "Geçersiz dil"
    )

    with pytest.raises(ValueError, match="Geçersiz dil"):
        workflow.generate_topics(language="de")
