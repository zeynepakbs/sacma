
from unittest.mock import MagicMock, patch

import pytest

from ai.gemini_client import GeminiClient


@patch("ai.gemini_client.genai.Client")
def test_gemini_client_initialization(mock_client):
    with patch("ai.gemini_client.GEMINI_API_KEY", "test-api-key"):
        client = GeminiClient()

    mock_client.assert_called_once_with(api_key="test-api-key")
    assert client.model_name == "gemini-3.5-flash-lite"


@patch("ai.gemini_client.genai.Client")
def test_generate_text(mock_client):
    mock_instance = mock_client.return_value

    mock_response = MagicMock()
    mock_response.text = "Test yanıtı"

    mock_instance.models.generate_content.return_value = mock_response

    with patch("ai.gemini_client.GEMINI_API_KEY", "test-api-key"):
        client = GeminiClient()

    result = client.generate_text("Test prompt")

    assert result == "Test yanıtı"

    mock_instance.models.generate_content.assert_called_once()


def test_empty_prompt():
    with patch("ai.gemini_client.GEMINI_API_KEY", "test-api-key"):
        client = GeminiClient()

    with pytest.raises(ValueError):
        client.generate_text(" ")
