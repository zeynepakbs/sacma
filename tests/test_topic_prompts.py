
import pytest

from modules.topic_generator.topic_prompts import (
    TOPIC_PROMPTS,
    get_topic_prompt,
)


def test_turkish_prompt():
    prompt = get_topic_prompt("tr")

    assert "belgesel" in prompt
    assert "10" in prompt


def test_english_prompt():
    prompt = get_topic_prompt("en")

    assert "documentary" in prompt
    assert "10" in prompt


def test_custom_topic_count():
    prompt = get_topic_prompt("tr", count=5)

    assert "5" in prompt


def test_maximum_topic_count():
    prompt = get_topic_prompt("tr", count=30)

    assert "30" in prompt


def test_unsupported_language():
    with pytest.raises(ValueError):
        get_topic_prompt("de")


def test_zero_topic_count():
    with pytest.raises(ValueError):
        get_topic_prompt("tr", count=0)


def test_excessive_topic_count():
    with pytest.raises(ValueError):
        get_topic_prompt("tr", count=31)


def test_invalid_topic_count_type():
    with pytest.raises(ValueError):
        get_topic_prompt("tr", count="five")


def test_boolean_topic_count():
    with pytest.raises(ValueError):
        get_topic_prompt("tr", count=True)


def test_both_languages_exist():
    assert "tr" in TOPIC_PROMPTS
    assert "en" in TOPIC_PROMPTS
