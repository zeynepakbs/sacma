import subprocess
import sys
from pathlib import Path

from core.config import BASE_DIR
from modules.voice_generator.providers.base_tts_provider import (
    BaseTTSProvider,
)


class PiperTTSProvider(BaseTTSProvider):
    """Local Piper TTS provider."""

    def __init__(self, model_path: str | Path | None = None):
        self.model_path = Path(
            model_path
            or BASE_DIR / "storage" / "models" / "piper"
            / "en_US-mike-medium.onnx"
        )

        if not self.model_path.is_file():
            raise FileNotFoundError(
                f"Piper model not found: {self.model_path}"
            )

    @property
    def provider_name(self) -> str:
        return "piper"

    @property
    def voice_name(self) -> str:
        return "Mike"

    def synthesize(
        self,
        text: str,
        output_path: str | Path,
    ) -> Path:
        if not isinstance(text, str) or not text.strip():
            raise ValueError("Text cannot be empty.")

        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        command = [
            sys.executable,
            "-m",
            "piper",
            "-m",
            str(self.model_path),
            "-f",
            str(output_path),
        ]

        subprocess.run(
            command,
            input=text.strip(),
            text=True,
            capture_output=True,
            check=True,
        )

        if not output_path.is_file():
            raise RuntimeError("Piper failed to generate audio.")

        return output_path