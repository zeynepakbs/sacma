
from unittest.mock import Mock

import pytest

from modules.research.research_generator import ResearchGenerator


@pytest.fixture
def mock_gemini_client():
    client = Mock()
    client.generate_text.return_value = (
        "Terk edilmiş şehirler hakkında kapsamlı bir araştırma."
    )
    return client


def test_generate_research_success(mock_gemini_client):
    generator = ResearchGenerator(
        gemini_client=mock_gemini_client
    )

    result = generator.generate_research(
        topic="Dünyanın terk edilmiş şehirleri",
        language="tr",
    )

    assert result == (
        "Terk edilmiş şehirler hakkında kapsamlı bir araştırma."
    )

    mock_gemini_client.generate_text.assert_called_once()

    prompt = mock_gemini_client.generate_text.call_args.kwargs["prompt"]

    assert "Dünyanın terk edilmiş şehirleri" in prompt


def test_generate_research_uses_correct_settings(mock_gemini_client):
    generator = ResearchGenerator(
        gemini_client=mock_gemini_client
    )

    generator.generate_research(
        topic="Interesting historical events",
        language="en",
    )

    mock_gemini_client.generate_text.assert_called_once()

    call_args = mock_gemini_client.generate_text.call_args.kwargs

    assert call_args["temperature"] == 0.5
    assert call_args["max_output_tokens"] == 8192


def test_generate_research_rejects_empty_topic(mock_gemini_client):
    generator = ResearchGenerator(
        gemini_client=mock_gemini_client
    )

    with pytest.raises(ValueError):
        generator.generate_research(topic="")

    mock_gemini_client.generate_text.assert_not_called()


def test_generate_research_rejects_unsupported_language(
    mock_gemini_client,
):
    generator = ResearchGenerator(
        gemini_client=mock_gemini_client
    )

    with pytest.raises(ValueError):
        generator.generate_research(
            topic="Test topic",
            language="de",
        )

    mock_gemini_client.generate_text.assert_not_called()


def test_generate_research_rejects_empty_response(
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = ""

    generator = ResearchGenerator(
        gemini_client=mock_gemini_client
    )

    with pytest.raises(RuntimeError):
        generator.generate_research(
            topic="Test topic",
            language="tr",
        )
