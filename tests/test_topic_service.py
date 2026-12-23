
import pytest
from unittest.mock import MagicMock

from modules.topic_generator.topic_service import TopicService


@pytest.fixture
def mock_repository():
    return MagicMock()


@pytest.fixture
def topic_service(mock_repository):
    service = TopicService.__new__(TopicService)
    service.repository = mock_repository
    return service


def test_create_project_from_topic(topic_service, mock_repository):
    mock_repository.create.return_value = "created_project"

    result = topic_service.create_project_from_topic(
        title="Uzayda yaşam",
        description="Bilimsel araştırma konusu",
    )

    assert result == "created_project"
    mock_repository.create.assert_called_once_with(
        title="Uzayda yaşam",
        description="Bilimsel araştırma konusu",
        topic="Uzayda yaşam",
        language="tr",
        script_length="short",
    )


def test_create_project_from_topic_with_custom_settings(
    topic_service,
    mock_repository,
):
    topic_service.create_project_from_topic(
        title="Artificial Intelligence",
        language="en",
        script_length="long",
    )

    mock_repository.create.assert_called_once_with(
        title="Artificial Intelligence",
        description=None,
        topic="Artificial Intelligence",
        language="en",
        script_length="long",
    )


def test_create_project_from_topic_rejects_empty_title(topic_service):
    with pytest.raises(ValueError):
        topic_service.create_project_from_topic("   ")


def test_create_project_from_topic_rejects_invalid_language(topic_service):
    with pytest.raises(ValueError):
        topic_service.create_project_from_topic(
            title="Test",
            language="de",
        )


def test_create_project_from_topic_rejects_invalid_length(topic_service):
    with pytest.raises(ValueError):
        topic_service.create_project_from_topic(
            title="Test",
            script_length="medium",
        )


def test_get_all_topics(topic_service, mock_repository):
    mock_repository.get_all.return_value = ["project1", "project2"]

    result = topic_service.get_all_topics()

    assert result == ["project1", "project2"]
    mock_repository.get_all.assert_called_once()


def test_get_topic(topic_service, mock_repository):
    mock_repository.get_by_id.return_value = "project"

    result = topic_service.get_topic("123")

    assert result == "project"
    mock_repository.get_by_id.assert_called_once_with("123")


def test_search_topics(topic_service, mock_repository):
    mock_repository.search.return_value = ["project"]

    result = topic_service.search_topics("uzay")

    assert result == ["project"]
    mock_repository.search.assert_called_once_with("uzay")


def test_delete_topic(topic_service, mock_repository):
    mock_repository.delete.return_value = True

    result = topic_service.delete_topic("123")

    assert result is True
    mock_repository.delete.assert_called_once_with("123")


def test_search_topics_rejects_empty_keyword(topic_service):
    with pytest.raises(ValueError):
        topic_service.search_topics("   ")
