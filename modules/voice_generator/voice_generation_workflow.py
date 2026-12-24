
from pathlib import Path
from uuid import uuid4

from pydub import AudioSegment
from sqlalchemy.orm import Session

from database.repositories.script_repository import ScriptRepository
from modules.project_manager.project_storage import ProjectStorage
from modules.voice_generator.voice_service import VoiceService
from modules.voice_generator.providers.piper_tts_provider import PiperTTSProvider


class VoiceGenerationWorkflow:
    """Coordinates script-to-audio generation and database persistence."""

    def __init__(
        self,
        db: Session,
        provider=None,
        storage=None,
    ):
        self.script_repository = ScriptRepository(db)
        self.voice_service = VoiceService(db)
        self.provider = provider or PiperTTSProvider()
        self.storage = storage or ProjectStorage()

    def generate_audio(self, script_id: str):
        if not isinstance(script_id, str) or not script_id.strip():
            raise ValueError("Script ID cannot be empty.")

        script = self.script_repository.get_by_id(script_id)

        if script is None:
            raise ValueError("Script does not exist.")

        if script.language.value != "en":
            raise ValueError(
                "Piper Mike currently supports English scripts only."
            )

        if not script.content or not script.content.strip():
            raise ValueError("Script content cannot be empty.")

        audio_dir = self.storage.get_audio_dir(script.project_id)
        audio_dir.mkdir(parents=True, exist_ok=True)

        unique_id = uuid4().hex[:8]

        filename = (
            f"script_v{script.version}_"
            f"{script.language.value}_"
            f"{self.provider.voice_name.lower()}_"
            f"{unique_id}.wav"
        )

        output_path = audio_dir / filename

        try:
            self.provider.synthesize(
                text=script.content,
                output_path=output_path,
            )

            audio = AudioSegment.from_wav(output_path)
            duration_seconds = len(audio) / 1000

            audio_asset = self.voice_service.create_audio_asset(
                script_id=script.id,
                language=script.language.value,
                file_path=str(output_path.resolve()),
                voice_provider=self.provider.provider_name,
                voice_name=self.provider.voice_name,
                duration_seconds=duration_seconds,
                audio_format="wav",
                status="completed",
                notes=f"Generated from script version {script.version}.",
            )

            return audio_asset

        except Exception:
            if output_path.exists():
                try:
                    output_path.unlink()
                except OSError:
                    pass

            raise
