from abc import ABC, abstractmethod
from pathlib import Path


class BaseTTSProvider(ABC):
    """Base interface for text-to-speech providers."""

    @property
    @abstractmethod
    def provider_name(self) -> str:
        pass

    @property
    @abstractmethod
    def voice_name(self) -> str:
        pass

    @abstractmethod
    def synthesize(
        self,
        text: str,
        output_path: str | Path,
    ) -> Path:
        """
        Convert text into speech and save the audio file.

        Returns:
            Path to the generated audio file.
        """
        pass