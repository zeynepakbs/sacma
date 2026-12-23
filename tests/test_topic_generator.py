
import pytest
from unittest.mock import MagicMock

from modules.topic_generator.topic_generator import TopicGenerator


@pytest.fixture
def mock_gemini_client():
    return MagicMock()


@pytest.fixture
def topic_generator(mock_gemini_client):
    return TopicGenerator(gemini_client=mock_gemini_client)


def test_generate_topics_success(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = (
        "1. Dünyanın en sessiz yerleri\n"
        "2. Hayvanların şaşırtıcı yetenekleri"
    )

    result = topic_generator.generate_topics()

    assert "Dünyanın en sessiz yerleri" in result
    mock_gemini_client.generate_text.assert_called_once()


def test_generate_topics_with_custom_language(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = "Topic 1"

    topic_generator.generate_topics(language="en")

    prompt = mock_gemini_client.generate_text.call_args.kwargs["prompt"]

    assert "documentary" in prompt


def test_generate_topics_with_custom_count(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = "Topic 1"

    topic_generator.generate_topics(count=5)

    prompt = mock_gemini_client.generate_text.call_args.kwargs["prompt"]

    assert "5" in prompt


def test_generate_topics_uses_correct_generation_settings(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = "Topic 1"

    topic_generator.generate_topics()

    mock_gemini_client.generate_text.assert_called_once_with(
        prompt=mock_gemini_client.generate_text.call_args.kwargs["prompt"],
        temperature=0.8,
        max_output_tokens=8192,
    )


def test_generate_topics_rejects_invalid_language(topic_generator):
    with pytest.raises(ValueError):
        topic_generator.generate_topics(language="de")


def test_generate_topics_rejects_empty_language(topic_generator):
    with pytest.raises(ValueError):
        topic_generator.generate_topics(language="")


def test_generate_topics_rejects_invalid_count(topic_generator):
    with pytest.raises(ValueError):
        topic_generator.generate_topics(count=0)


def test_generate_topics_rejects_excessive_count(topic_generator):
    with pytest.raises(ValueError):
        topic_generator.generate_topics(count=31)


def test_generate_topics_rejects_invalid_count_type(topic_generator):
    with pytest.raises(ValueError):
        topic_generator.generate_topics(count="five")


def test_generate_topics_rejects_empty_response(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = ""

    with pytest.raises(RuntimeError):
        topic_generator.generate_topics()


def test_generate_topics_rejects_whitespace_response(
    topic_generator,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = "   "

    with pytest.raises(RuntimeError):
        topic_generator.generate_topics()
