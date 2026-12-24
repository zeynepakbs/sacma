
import pytest
from pathlib import Path
from pydub import AudioSegment

from database.db import SessionLocal
from database.repositories.project_repository import ProjectRepository
from database.repositories.script_repository import ScriptRepository
from modules.voice_generator.voice_service import VoiceService
from modules.voice_generator.audio_asset_manager import AudioAssetManager
from modules.project_manager.project_storage import ProjectStorage

from database.models.script import ScriptLanguage, ScriptLengthType


@pytest.fixture
def audio_environment(tmp_path):
    db = SessionLocal()

    storage = ProjectStorage(
        projects_dir=tmp_path / "projects"
    )

    project_repository = ProjectRepository(db)
    script_repository = ScriptRepository(db)

    project = project_repository.create(
        title="Audio Manager Test",
        topic="Test Topic",
    )

    storage.create_project_directories(project.id)

    script = script_repository.create(
        project_id=project.id,
        title="Test Script",
        content="This is a test script.",
        language=ScriptLanguage.ENGLISH,
        length_type=ScriptLengthType.SHORT,
    )

    audio_dir = storage.get_audio_dir(project.id)
    audio_dir.mkdir(parents=True, exist_ok=True)

    audio_path = audio_dir / "test_audio.wav"

    AudioSegment.silent(
        duration=2000,
        frame_rate=44100,
    ).export(audio_path, format="wav")

    voice_service = VoiceService(db)

    audio = voice_service.create_audio_asset(
        script_id=script.id,
        language="en",
        voice_provider="test_provider",
        voice_name="test_voice",
        file_path=str(audio_path.resolve()),
        duration_seconds=2.0,
        audio_format="wav",
        status="completed",
    )

    manager = AudioAssetManager(
        db=db,
        storage=storage,
    )

    yield {
        "db": db,
        "project": project,
        "script": script,
        "audio": audio,
        "audio_path": audio_path,
        "storage": storage,
        "manager": manager,
        "voice_service": voice_service,
    }

    db.rollback()

    project_repository.delete(project.id)
    storage.delete_project_directories(project.id)

    db.close()


def test_get_audio_asset_info(audio_environment):
    manager = audio_environment["manager"]
    audio = audio_environment["audio"]

    info = manager.get_audio_asset_info(audio.id)

    assert info["id"] == audio.id
    assert info["file_exists"] is True
    assert info["file_size_bytes"] > 0
    assert info["technical_info"]["format"] == "wav"
    assert info["technical_info"]["channels"] == 1


def test_get_project_audio_assets(audio_environment):
    manager = audio_environment["manager"]
    project = audio_environment["project"]

    assets = manager.get_project_audio_assets(project.id)

    assert len(assets) == 1
    assert assets[0]["project_id"] == project.id


def test_find_missing_files(audio_environment):
    manager = audio_environment["manager"]
    audio = audio_environment["audio"]
    audio_path = audio_environment["audio_path"]

    audio_path.unlink()

    missing = manager.find_missing_files(audio.project_id)

    assert len(missing) == 1
    assert missing[0]["id"] == audio.id
    assert missing[0]["file_exists"] is False


def test_delete_audio_file(audio_environment):
    manager = audio_environment["manager"]
    voice_service = audio_environment["voice_service"]
    audio = audio_environment["audio"]
    audio_path = audio_environment["audio_path"]

    result = manager.delete_audio_file(audio.id)

    assert result is True
    assert not audio_path.exists()

    # Physical deletion must not delete the database record.
    retrieved = voice_service.get_audio(audio.id)

    assert retrieved is not None


def test_delete_audio_file_outside_project_directory(
    audio_environment,
    tmp_path,
):
    manager = audio_environment["manager"]
    audio = audio_environment["audio"]

    outside_file = tmp_path / "outside.wav"

    AudioSegment.silent(duration=1000).export(
        outside_file,
        format="wav",
    )

    audio.file_path = str(outside_file.resolve())
    audio_environment["db"].commit()

    with pytest.raises(ValueError):
        manager.delete_audio_file(audio.id)

    assert outside_file.exists()


def test_delete_audio_file_missing_file(audio_environment):
    manager = audio_environment["manager"]
    audio = audio_environment["audio"]
    audio_path = audio_environment["audio_path"]

    audio_path.unlink()

    result = manager.delete_audio_file(audio.id)

    assert result is False


def test_get_audio_asset_info_not_found(audio_environment):
    manager = audio_environment["manager"]

    with pytest.raises(ValueError):
        manager.get_audio_asset_info("non-existent-id")
