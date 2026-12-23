
from urllib.parse import urlparse

from tavily import TavilyClient

from core.config import TAVILY_API_KEY
from modules.research.providers.base_search_provider import (
    BaseSearchProvider,
    SearchResult,
)


class TavilySearchProvider(BaseSearchProvider):
    """
    Tavily API kullanarak internet araması yapan sağlayıcı.
    """

    def __init__(self):
        if not TAVILY_API_KEY:
            raise ValueError(
                "TAVILY_API_KEY bulunamadı. .env dosyanı kontrol et."
            )

        self.client = TavilyClient(api_key=TAVILY_API_KEY)

    def search(
        self,
        query: str,
        max_results: int = 10,
    ) -> list[SearchResult]:

        if not isinstance(query, str) or not query.strip():
            raise ValueError("Arama sorgusu boş olamaz.")

        if (
            not isinstance(max_results, int)
            or isinstance(max_results, bool)
        ):
            raise ValueError(
                "Maksimum sonuç sayısı tam sayı olmalıdır."
            )

        if max_results < 1 or max_results > 20:
            raise ValueError(
                "Sonuç sayısı 1 ile 20 arasında olmalıdır."
            )

        response = self.client.search(
            query=query.strip(),
            search_depth="advanced",
            max_results=max_results,
        )

        results = []

        for item in response.get("results", []):
            url = item.get("url")
            title = item.get("title")

            if not url or not title:
                continue

            domain = urlparse(url).netloc

            results.append(
                SearchResult(
                    title=title,
                    url=url,
                    snippet=item.get("content"),
                    source_name=domain or None,
                )
            )

        return results
