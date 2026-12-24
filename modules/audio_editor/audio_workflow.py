
from pathlib import Path
from uuid import uuid4

from pydub import AudioSegment

from modules.audio_editor.audio_editor_service import AudioEditorService
from modules.project_manager.project_storage import ProjectStorage
from modules.voice_generator.audio_asset_manager import AudioAssetManager
from modules.voice_generator.voice_service import VoiceService


class AudioWorkflow:
    """Coordinates audio editing and saves edited audio as new assets."""

    def __init__(
        self,
        db,
        storage: ProjectStorage | None = None,
        editor: AudioEditorService | None = None,
        asset_manager: AudioAssetManager | None = None,
    ):
        self.voice_service = VoiceService(db)
        self.storage = storage or ProjectStorage()
        self.editor = editor or AudioEditorService()
        self.asset_manager = asset_manager or AudioAssetManager(
            db,
            storage=self.storage,
            editor=self.editor,
        )

    def trim_audio(
        self,
        audio_id: str,
        start_seconds: float,
        end_seconds: float,
    ):
        return self._edit_audio(
            audio_id,
            "trim",
            lambda source, output: self.editor.trim_audio(
                source,
                start_seconds,
                end_seconds,
                output_name=output,
            ),
        )

    def change_volume(self, audio_id: str, volume_db: float):
        return self._edit_audio(
            audio_id,
            "volume",
            lambda source, output: self.editor.change_volume(
                source,
                volume_db,
                output_name=output,
            ),
        )

    def change_speed(self, audio_id: str, speed: float):
        return self._edit_audio(
            audio_id,
            "speed",
            lambda source, output: self.editor.change_speed(
                source,
                speed,
                output_name=output,
            ),
        )

    def merge_audio(self, audio_ids: list[str]):
        if not isinstance(audio_ids, list) or len(audio_ids) < 2:
            raise ValueError("At least two audio assets are required.")

        audios = [
            self.voice_service.get_audio(audio_id)
            for audio_id in audio_ids
        ]

        if any(audio is None for audio in audios):
            raise ValueError("One or more audio assets were not found.")

        project_ids = {audio.project_id for audio in audios}
        script_ids = {audio.script_id for audio in audios}
        languages = {audio.language for audio in audios}

        if len(project_ids) != 1:
            raise ValueError("All audio assets must belong to the same project.")

        if len(script_ids) != 1:
            raise ValueError("All audio assets must belong to the same script.")

        if len(languages) != 1:
            raise ValueError("All audio assets must use the same language.")

        project_id = audios[0].project_id
        audio_dir = self.storage.get_audio_dir(project_id)
        audio_dir.mkdir(parents=True, exist_ok=True)

        output_name = f"merged_{uuid4().hex[:8]}.wav"
        output_path = audio_dir / output_name

        source_paths = [audio.file_path for audio in audios]

        for path in source_paths:
            if not Path(path).is_file():
                raise FileNotFoundError(f"Audio file not found: {path}")

        try:
            result_path = self.editor.merge_audio(
                source_paths,
                output_name=str(output_path),
            )
            return self._save_asset(
                audios[0],
                result_path,
                "Merged audio",
            )
        except Exception:
            if output_path.exists():
                output_path.unlink()
            raise

    def _edit_audio(self, audio_id: str, operation: str, edit_function):
        audio = self.voice_service.get_audio(audio_id)

        if audio is None:
            raise ValueError("Audio asset not found.")

        source_path = Path(audio.file_path)

        if not source_path.is_file():
            raise FileNotFoundError("Source audio file does not exist.")

        audio_dir = self.storage.get_audio_dir(audio.project_id)
        audio_dir.mkdir(parents=True, exist_ok=True)

        output_name = (
            f"{operation}_{uuid4().hex[:8]}."
            f"{audio.format.lower()}"
        )
        output_path = audio_dir / output_name

        try:
            result_path = edit_function(
                str(source_path),
                str(output_path),
            )
            return self._save_asset(
                audio,
                result_path,
                f"Audio edited: {operation}",
            )
        except Exception:
            if output_path.exists():
                output_path.unlink()
            raise

    def _save_asset(self, original_audio, result_path, notes: str):
        result_path = Path(result_path)

        if not result_path.is_file():
            raise FileNotFoundError("Edited audio file was not created.")

        try:
            audio_segment = AudioSegment.from_file(str(result_path))
            duration = len(audio_segment) / 1000
            audio_format = result_path.suffix.lstrip(".").lower()

            return self.voice_service.create_audio_asset(
                script_id=original_audio.script_id,
                language=original_audio.language,
                file_path=str(result_path),
                voice_provider=original_audio.voice_provider,
                voice_name=original_audio.voice_name,
                duration_seconds=duration,
                audio_format=audio_format,
                status="completed",
                notes=notes,
            )
        except Exception:
            result_path.unlink(missing_ok=True)
            raise
