
from database.db import SessionLocal
from database.repositories.project_repository import ProjectRepository
from database.repositories.script_repository import ScriptRepository
from database.repositories.audio_asset_repository import AudioAssetRepository

from database.models.script import ScriptLanguage, ScriptLengthType


def test_audio_asset_repository():

    db = SessionLocal()

    try:
        project_repository = ProjectRepository(db)
        script_repository = ScriptRepository(db)
        audio_repository = AudioAssetRepository(db)

        # CREATE PROJECT
        project = project_repository.create(
            title="Audio Test",
            topic="World History",
        )

        # CREATE SCRIPT
        script = script_repository.create(
            project_id=project.id,
            title="Roman Empire",
            content="The Roman Empire was one of the greatest empires.",
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        # CREATE AUDIO ASSET
        audio = audio_repository.create(
            project_id=project.id,
            script_id=script.id,
            language=ScriptLanguage.ENGLISH,
            voice_provider="test_provider",
            voice_name="test_voice",
            file_path="storage/projects/test/audio.mp3",
            duration_seconds=120.5,
            format="mp3",
            status="completed",
        )

        assert audio.id is not None
        assert audio.project_id == project.id
        assert audio.script_id == script.id
        assert audio.voice_name == "test_voice"

        # GET BY ID
        retrieved_audio = audio_repository.get_by_id(audio.id)

        assert retrieved_audio is not None
        assert retrieved_audio.id == audio.id

        # GET BY PROJECT
        project_audios = audio_repository.get_by_project(project.id)

        assert len(project_audios) == 1

        # GET BY SCRIPT
        script_audios = audio_repository.get_by_script(script.id)

        assert len(script_audios) == 1

        # UPDATE
        updated_audio = audio_repository.update(
            audio.id,
            voice_name="updated_voice",
            duration_seconds=135.0,
        )

        assert updated_audio is not None
        assert updated_audio.voice_name == "updated_voice"
        assert updated_audio.duration_seconds == 135.0

        # DELETE AUDIO RECORD
        deleted = audio_repository.delete(audio.id)

        assert deleted is True
        assert audio_repository.get_by_id(audio.id) is None

        # DELETE PROJECT
        project_repository.delete(project.id)

    finally:
        db.close()
