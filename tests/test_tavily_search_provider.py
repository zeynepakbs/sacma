
import pytest

import modules.research.providers.tavily_search_provider as tavily_module
from modules.research.providers.tavily_search_provider import (
    TavilySearchProvider,
)


class FakeTavilyClient:
    def __init__(self, api_key):
        self.api_key = api_key
        self.search_calls = []

    def search(self, **kwargs):
        self.search_calls.append(kwargs)

        return {
            "results": [
                {
                    "title": "Octopus Intelligence",
                    "url": "https://example.com/octopus",
                    "content": "Octopuses have remarkable intelligence.",
                },
                {
                    "title": "Octopus Memory",
                    "url": "https://science.example.org/memory",
                    "content": "Octopuses can learn and remember.",
                },
                {
                    "title": "",
                    "url": "https://example.com/invalid",
                    "content": "Invalid result.",
                },
            ]
        }


@pytest.fixture
def provider(monkeypatch):
    monkeypatch.setattr(
        tavily_module,
        "TAVILY_API_KEY",
        "fake-api-key",
    )

    monkeypatch.setattr(
        tavily_module,
        "TavilyClient",
        FakeTavilyClient,
    )

    return TavilySearchProvider()


def test_provider_initialization_without_api_key(monkeypatch):
    monkeypatch.setattr(
        tavily_module,
        "TAVILY_API_KEY",
        "",
    )

    with pytest.raises(ValueError):
        TavilySearchProvider()


def test_search_returns_valid_results(provider):
    results = provider.search(
        "octopus intelligence",
        max_results=3,
    )

    assert len(results) == 2
    assert results[0].title == "Octopus Intelligence"
    assert results[0].url == "https://example.com/octopus"
    assert results[0].snippet == (
        "Octopuses have remarkable intelligence."
    )
    assert results[0].source_name == "example.com"


def test_search_uses_correct_query_and_parameters(provider):
    provider.search("octopus intelligence", max_results=3)

    assert provider.client.search_calls == [
        {
            "query": "octopus intelligence",
            "search_depth": "advanced",
            "max_results": 3,
        }
    ]


def test_search_strips_query_whitespace(provider):
    provider.search("  octopus intelligence  ")

    call = provider.client.search_calls[0]

    assert call["query"] == "octopus intelligence"


@pytest.mark.parametrize(
    "query",
    [
        "",
        "   ",
        None,
        123,
    ],
)
def test_search_rejects_invalid_query(provider, query):
    with pytest.raises(ValueError):
        provider.search(query)


@pytest.mark.parametrize(
    "max_results",
    [
        0,
        21,
        -1,
        1.5,
        "3",
        True,
    ],
)
def test_search_rejects_invalid_max_results(
    provider,
    max_results,
):
    with pytest.raises(ValueError):
        provider.search(
            "octopus intelligence",
            max_results=max_results,
        )


def test_search_accepts_maximum_result_limit(provider):
    results = provider.search(
        "octopus intelligence",
        max_results=20,
    )

    assert len(results) == 2

    call = provider.client.search_calls[0]

    assert call["max_results"] == 20
