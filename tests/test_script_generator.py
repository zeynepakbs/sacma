
from unittest.mock import Mock

import pytest

from database.models.research import Research, Source
from database.models.script import ScriptLanguage, ScriptLengthType
from modules.script_generator.script_generator import ScriptGenerator


@pytest.fixture
def sample_research():
    research = Research(
        title="Dünyanın İlginç Terk Edilmiş Şehirleri",
        content="Bazı şehirler ekonomik, çevresel ve siyasi nedenlerle terk edilmiştir.",
    )

    research.sources = [
        Source(
            title="Abandoned Cities Research",
            url="https://example.com/research",
            source_type="article",
            description="Terk edilmiş şehirler hakkında araştırma.",
        )
    ]

    return research


@pytest.fixture
def mock_gemini_client():
    client = Mock()
    client.generate_text.return_value = (
        "Dünyada zamanın durduğu bazı şehirler var..."
    )
    return client


def test_generate_script_success(sample_research, mock_gemini_client):
    generator = ScriptGenerator(gemini_client=mock_gemini_client)

    result = generator.generate_script(
        research=sample_research,
        language=ScriptLanguage.TURKISH,
        length_type=ScriptLengthType.SHORT,
    )

    assert result == "Dünyada zamanın durduğu bazı şehirler var..."

    mock_gemini_client.generate_text.assert_called_once()

    prompt = mock_gemini_client.generate_text.call_args.kwargs["prompt"]

    assert sample_research.title in prompt
    assert sample_research.content in prompt
    assert "Abandoned Cities Research" in prompt
    assert "https://example.com/research" in prompt


def test_generate_script_rejects_invalid_research(mock_gemini_client):
    generator = ScriptGenerator(gemini_client=mock_gemini_client)

    with pytest.raises(ValueError):
        generator.generate_script(research="invalid")

    mock_gemini_client.generate_text.assert_not_called()


def test_generate_script_rejects_invalid_language(
    sample_research,
    mock_gemini_client,
):
    generator = ScriptGenerator(gemini_client=mock_gemini_client)

    with pytest.raises(ValueError):
        generator.generate_script(
            research=sample_research,
            language="de",
        )

    mock_gemini_client.generate_text.assert_not_called()


def test_generate_script_rejects_empty_response(
    sample_research,
    mock_gemini_client,
):
    mock_gemini_client.generate_text.return_value = ""

    generator = ScriptGenerator(gemini_client=mock_gemini_client)

    with pytest.raises(RuntimeError):
        generator.generate_script(research=sample_research)


def test_build_research_context_without_sources():
    research = Research(
        title="Test Research",
        content="Test content",
    )

    context = ScriptGenerator._build_research_context(research)

    assert context == "No additional sources were provided."
