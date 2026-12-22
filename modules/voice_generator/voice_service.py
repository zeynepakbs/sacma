
from typing import Optional

from sqlalchemy.orm import Session

from database.models.audio_asset import AudioAsset
from database.models.script import Script
from database.repositories.audio_asset_repository import AudioAssetRepository
from database.repositories.script_repository import ScriptRepository


class VoiceService:
    def __init__(self, db: Session):
        self.audio_repository = AudioAssetRepository(db)
        self.script_repository = ScriptRepository(db)

    def create_audio_asset(
        self,
        script_id: str,
        language: str,
        file_path: str,
        voice_provider: Optional[str] = None,
        voice_name: Optional[str] = None,
        duration_seconds: Optional[float] = None,
        audio_format: str = "mp3",
        status: str = "completed",
        notes: Optional[str] = None,
    ) -> AudioAsset:

        if not isinstance(script_id, str) or not script_id.strip():
            raise ValueError("Script ID cannot be empty.")

        if not isinstance(language, str) or language not in {"tr", "en"}:
            raise ValueError("Language must be 'tr' or 'en'.")

        if not isinstance(file_path, str) or not file_path.strip():
            raise ValueError("Audio file path cannot be empty.")

        if not isinstance(audio_format, str) or not audio_format.strip():
            raise ValueError("Audio format cannot be empty.")

        if duration_seconds is not None:
            if not isinstance(duration_seconds, (int, float)):
                raise ValueError("Duration must be a number.")

            if duration_seconds < 0:
                raise ValueError("Duration cannot be negative.")

        script = self.script_repository.get_by_id(script_id)

        if script is None:
            raise ValueError("Script does not exist.")

        if script.language.value != language:
            raise ValueError("Audio language must match script language.")

        return self.audio_repository.create(
            project_id=script.project_id,
            script_id=script.id,
            language=language,
            voice_provider=voice_provider,
            voice_name=voice_name,
            file_path=file_path.strip(),
            duration_seconds=duration_seconds,
            format=audio_format.strip().lower(),
            status=status,
            notes=notes,
        )

    def get_audio(self, audio_id: str) -> Optional[AudioAsset]:
        if not isinstance(audio_id, str) or not audio_id.strip():
            return None

        return self.audio_repository.get_by_id(audio_id)

    def get_project_audio(self, project_id: str) -> list[AudioAsset]:
        if not isinstance(project_id, str) or not project_id.strip():
            return []

        return self.audio_repository.get_by_project(project_id)

    def get_script_audio(self, script_id: str) -> list[AudioAsset]:
        if not isinstance(script_id, str) or not script_id.strip():
            return []

        return self.audio_repository.get_by_script(script_id)

    def update_audio(
        self,
        audio_id: str,
        **updates,
    ) -> Optional[AudioAsset]:

        if not isinstance(audio_id, str) or not audio_id.strip():
            return None

        allowed_fields = {
            "voice_provider",
            "voice_name",
            "file_path",
            "duration_seconds",
            "format",
            "status",
            "notes",
        }

        invalid_fields = set(updates) - allowed_fields

        if invalid_fields:
            raise ValueError(
                f"Unsupported audio fields: {', '.join(sorted(invalid_fields))}"
            )

        if "file_path" in updates:
            if not isinstance(updates["file_path"], str) or not updates["file_path"].strip():
                raise ValueError("Audio file path cannot be empty.")

            updates["file_path"] = updates["file_path"].strip()

        if "duration_seconds" in updates:
            duration = updates["duration_seconds"]

            if duration is not None:
                if not isinstance(duration, (int, float)) or duration < 0:
                    raise ValueError("Invalid audio duration.")

        if "format" in updates:
            audio_format = updates["format"]

            if not isinstance(audio_format, str) or not audio_format.strip():
                raise ValueError("Audio format cannot be empty.")

            updates["format"] = audio_format.strip().lower()

        return self.audio_repository.update(audio_id, **updates)

    def delete_audio(self, audio_id: str) -> bool:
        if not isinstance(audio_id, str) or not audio_id.strip():
            return False

        # Only the database record is deleted.
        # The physical audio file remains untouched.
        return self.audio_repository.delete(audio_id)
