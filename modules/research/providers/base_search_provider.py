
from abc import ABC, abstractmethod
from dataclasses import dataclass
from typing import Optional


@dataclass
class SearchResult:
    title: str
    url: str
    snippet: Optional[str] = None
    source_name: Optional[str] = None


class BaseSearchProvider(ABC):
    """
    Tüm web arama sağlayıcılarının uygulaması gereken temel sınıf.
    """

    @abstractmethod
    def search(
        self,
        query: str,
        max_results: int = 10,
    ) -> list[SearchResult]:
        """
        Verilen sorgu için web araması yapar.

        Args:
            query: Aranacak konu.
            max_results: Döndürülecek maksimum sonuç sayısı.

        Returns:
            SearchResult nesnelerinden oluşan liste.
        """
        pass
