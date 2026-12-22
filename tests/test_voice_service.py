
import pytest

from database.db import SessionLocal
from database.models.project import ProjectLanguage, ScriptLength
from database.models.script import ScriptLanguage, ScriptLengthType

from modules.project_manager.project_service import ProjectService
from modules.script_generator.script_service import ScriptService
from modules.voice_generator.voice_service import VoiceService


def test_voice_service():
    db = SessionLocal()

    try:
        project_service = ProjectService(db)
        script_service = ScriptService(db)
        voice_service = VoiceService(db)

        project = project_service.create_project(
            title="Voice Service Test",
            topic="Ancient History",
            language=ProjectLanguage.TURKISH,
            script_length=ScriptLength.SHORT,
        )

        script = script_service.create_script(
            project_id=project.id,
            title="Test Script",
            content="This is a test narration.",
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        audio = voice_service.create_audio_asset(
            script_id=script.id,
            language="en",
            file_path="storage/projects/test/audio/test.mp3",
            voice_provider="test_provider",
            voice_name="test_voice",
            duration_seconds=120.5,
            audio_format="mp3",
        )

        assert audio.id is not None
        assert audio.project_id == project.id
        assert audio.script_id == script.id
        assert audio.language == "en"
        assert audio.duration_seconds == 120.5

        retrieved = voice_service.get_audio(audio.id)

        assert retrieved is not None
        assert retrieved.id == audio.id

        project_audio = voice_service.get_project_audio(project.id)

        assert any(item.id == audio.id for item in project_audio)

        script_audio = voice_service.get_script_audio(script.id)

        assert len(script_audio) == 1
        assert script_audio[0].id == audio.id

        updated = voice_service.update_audio(
            audio.id,
            voice_name="updated_voice",
            duration_seconds=125.0,
        )

        assert updated is not None
        assert updated.voice_name == "updated_voice"
        assert updated.duration_seconds == 125.0

        with pytest.raises(ValueError):
            voice_service.create_audio_asset(
                script_id=script.id,
                language="fr",
                file_path="test.mp3",
            )

        with pytest.raises(ValueError):
            voice_service.create_audio_asset(
                script_id="nonexistent-script",
                language="en",
                file_path="test.mp3",
            )

        with pytest.raises(ValueError):
            voice_service.create_audio_asset(
                script_id=script.id,
                language="en",
                file_path="test.mp3",
                duration_seconds=-1,
            )

        with pytest.raises(ValueError):
            voice_service.update_audio(
                audio.id,
                unknown_field="invalid",
            )

        # Creating a second audio file for the same script is allowed.
        second_audio = voice_service.create_audio_asset(
            script_id=script.id,
            language="en",
            file_path="storage/projects/test/audio/test_second.mp3",
            voice_provider="another_provider",
            voice_name="another_voice",
        )

        assert second_audio.id != audio.id
        assert len(voice_service.get_script_audio(script.id)) == 2

        # Deleting audio metadata does not delete the script.
        assert voice_service.delete_audio(audio.id) is True
        assert voice_service.delete_audio(audio.id) is False

        assert script_service.get_script(script.id) is not None

        assert project_service.delete_project(project.id) is True

    finally:
        db.close()
