
from pathlib import Path
from typing import Any

from modules.project_manager.project_storage import ProjectStorage
from modules.voice_generator.voice_service import VoiceService
from modules.audio_editor.audio_editor_service import AudioEditorService


class AudioAssetManager:
    """Manages physical audio files and their database records."""

    def __init__(
        self,
        db,
        storage: ProjectStorage | None = None,
        editor: AudioEditorService | None = None,
    ):
        self.voice_service = VoiceService(db)
        self.storage = storage or ProjectStorage()
        self.editor = editor or AudioEditorService()

    def get_audio_asset_info(self, audio_id: str) -> dict[str, Any]:
        """Return database and technical information for an audio asset."""
        audio = self.voice_service.get_audio(audio_id)

        if audio is None:
            raise ValueError("Audio asset not found.")

        file_path = Path(audio.file_path)

        info = {
            "id": audio.id,
            "project_id": audio.project_id,
            "script_id": audio.script_id,
            "language": audio.language,
            "voice_provider": audio.voice_provider,
            "voice_name": audio.voice_name,
            "file_path": str(file_path),
            "duration_seconds": audio.duration_seconds,
            "format": audio.format,
            "status": audio.status,
            "file_exists": file_path.is_file(),
            "file_size_bytes": None,
            "technical_info": None,
        }

        if file_path.is_file():
            info["file_size_bytes"] = file_path.stat().st_size
            info["technical_info"] = self.editor.get_audio_info(
                str(file_path)
            )

        return info

    def get_project_audio_assets(self, project_id: str) -> list[dict[str, Any]]:
        """Return all audio assets belonging to a project."""
        audios = self.voice_service.get_project_audio(project_id)

        return [
            self.get_audio_asset_info(audio.id)
            for audio in audios
        ]

    def find_missing_files(self, project_id: str) -> list[dict[str, Any]]:
        """Find database records whose physical audio files are missing."""
        assets = self.get_project_audio_assets(project_id)

        return [
            asset
            for asset in assets
            if not asset["file_exists"]
        ]

    def delete_audio_file(self, audio_id: str) -> bool:
        """Delete an audio file only if it belongs to the project's audio directory."""
        audio = self.voice_service.get_audio(audio_id)

        if audio is None:
           raise ValueError("Audio asset not found.")

        file_path = Path(audio.file_path).resolve()
        audio_dir = self.storage.get_audio_dir(audio.project_id).resolve()

        if not file_path.is_relative_to(audio_dir):
           raise ValueError("Audio file is outside the project audio directory.")

        if not file_path.is_file():
           return False

        file_path.unlink()
        return True