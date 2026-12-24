
from pathlib import Path
from tempfile import TemporaryDirectory

import pytest
from pydub import AudioSegment

from database.db import SessionLocal
from database.models.project import ProjectLanguage, ScriptLength
from database.models.script import ScriptLanguage, ScriptLengthType

from modules.project_manager.project_service import ProjectService
from modules.project_manager.project_storage import ProjectStorage
from modules.script_generator.script_service import ScriptService
from modules.voice_generator.voice_generation_workflow import (
    VoiceGenerationWorkflow,
)


class FakeTTSProvider:
    provider_name = "fake"
    voice_name = "TestVoice"

    def synthesize(self, text: str, output_path: str | Path) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        audio = AudioSegment.silent(duration=1500)
        audio.export(output_path, format="wav")

        return output_path


class FailingTTSProvider:
    provider_name = "fake"
    voice_name = "FailingVoice"

    def synthesize(self, text: str, output_path: str | Path) -> Path:
        output_path = Path(output_path)
        output_path.parent.mkdir(parents=True, exist_ok=True)

        output_path.write_bytes(b"partial audio data")

        raise RuntimeError("TTS generation failed.")


def create_test_script(db, project_id):
    script_service = ScriptService(db)

    return script_service.create_script(
        project_id=project_id,
        title="English Test Script",
        content="This is a test narration.",
        language=ScriptLanguage.ENGLISH,
        length_type=ScriptLengthType.SHORT,
    )


def test_voice_generation_workflow():
    db = SessionLocal()
    project_service = ProjectService(db)
    project = None

    try:
        with TemporaryDirectory() as temp_dir:
            storage = ProjectStorage(Path(temp_dir))

            project = project_service.create_project(
                title="Voice Workflow Test",
                topic="Interesting Science",
                language=ProjectLanguage.TURKISH,
                script_length=ScriptLength.SHORT,
            )

            script = create_test_script(db, project.id)

            workflow = VoiceGenerationWorkflow(
                db=db,
                provider=FakeTTSProvider(),
                storage=storage,
            )

            audio_asset = workflow.generate_audio(script.id)
            audio_path = Path(audio_asset.file_path)

            assert audio_asset.id is not None
            assert audio_asset.project_id == project.id
            assert audio_asset.script_id == script.id
            assert audio_asset.language == "en"
            assert audio_asset.voice_provider == "fake"
            assert audio_asset.voice_name == "TestVoice"
            assert audio_asset.format == "wav"
            assert audio_asset.duration_seconds == pytest.approx(1.5)

            assert audio_path.exists()
            assert audio_path.parent == storage.get_audio_dir(project.id)

            # Generating another audio must preserve the first file.
            second_audio = workflow.generate_audio(script.id)

            assert second_audio.id != audio_asset.id
            assert audio_path.exists()

    finally:
        if project is not None:
            project_service.delete_project(project.id)
        db.close()


def test_failed_tts_generation_removes_partial_file():
    db = SessionLocal()
    project_service = ProjectService(db)
    project = None

    try:
        with TemporaryDirectory() as temp_dir:
            storage = ProjectStorage(Path(temp_dir))

            project = project_service.create_project(
                title="Failed TTS Test",
                topic="Test Topic",
                language=ProjectLanguage.ENGLISH,
                script_length=ScriptLength.SHORT,
            )

            script = create_test_script(db, project.id)

            workflow = VoiceGenerationWorkflow(
                db=db,
                provider=FailingTTSProvider(),
                storage=storage,
            )

            with pytest.raises(RuntimeError, match="TTS generation failed"):
                workflow.generate_audio(script.id)

            audio_files = list(
                storage.get_audio_dir(project.id).glob("*.wav")
            )

            assert audio_files == []

    finally:
        if project is not None:
            project_service.delete_project(project.id)
        db.close()


def test_database_failure_removes_generated_audio(monkeypatch):
    db = SessionLocal()
    project_service = ProjectService(db)
    project = None

    try:
        with TemporaryDirectory() as temp_dir:
            storage = ProjectStorage(Path(temp_dir))

            project = project_service.create_project(
                title="Database Failure Test",
                topic="Test Topic",
                language=ProjectLanguage.ENGLISH,
                script_length=ScriptLength.SHORT,
            )

            script = create_test_script(db, project.id)

            workflow = VoiceGenerationWorkflow(
                db=db,
                provider=FakeTTSProvider(),
                storage=storage,
            )

            def fail_database_save(**kwargs):
                raise RuntimeError("Database save failed.")

            monkeypatch.setattr(
                workflow.voice_service,
                "create_audio_asset",
                fail_database_save,
            )

            with pytest.raises(RuntimeError, match="Database save failed"):
                workflow.generate_audio(script.id)

            audio_files = list(
                storage.get_audio_dir(project.id).glob("*.wav")
            )

            assert audio_files == []

    finally:
        if project is not None:
            project_service.delete_project(project.id)
        db.close()
