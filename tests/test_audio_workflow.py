
import pytest
from pathlib import Path
from unittest.mock import MagicMock

from pydub import AudioSegment

from modules.audio_editor.audio_workflow import AudioWorkflow



@pytest.fixture
def workflow(tmp_path):
    db = MagicMock()
    storage = MagicMock()
    editor = MagicMock()
    asset_manager = MagicMock()
    voice_service = MagicMock()

    storage.get_audio_dir.return_value = tmp_path / "project_audio"

    service = AudioWorkflow(
        db=db,
        storage=storage,
        editor=editor,
        asset_manager=asset_manager,
    )

    service.voice_service = voice_service

    return service, editor, storage, tmp_path



@pytest.fixture
def original_audio(tmp_path):
    audio_path = tmp_path / "original.wav"
    AudioSegment.silent(duration=2000).export(
        audio_path,
        format="wav",
    )

    audio = MagicMock()
    audio.id = "audio-1"
    audio.project_id = "project-1"
    audio.script_id = "script-1"
    audio.language = "en"
    audio.file_path = str(audio_path)
    audio.format = "wav"
    audio.voice_provider = "Piper"
    audio.voice_name = "Mike"

    return audio


def create_output(output_path):
    output_path = Path(output_path)
    output_path.parent.mkdir(parents=True, exist_ok=True)

    AudioSegment.silent(duration=1000).export(
        output_path,
        format=output_path.suffix.lstrip("."),
    )

    return output_path


def test_trim_audio_creates_new_asset(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    service.voice_service.get_audio.return_value = original_audio

    def fake_trim(source, start, end, output_name=None):
        return create_output(output_name)

    editor.trim_audio.side_effect = fake_trim

    created_asset = MagicMock()
    service.voice_service.create_audio_asset.return_value = created_asset

    result = service.trim_audio(
        "audio-1",
        0.5,
        1.5,
    )

    assert result == created_asset
    assert Path(original_audio.file_path).exists()
    service.voice_service.create_audio_asset.assert_called_once()


def test_change_volume_creates_new_asset(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    service.voice_service.get_audio.return_value = original_audio

    def fake_volume(source, volume, output_name=None):
        return create_output(output_name)

    editor.change_volume.side_effect = fake_volume
    service.voice_service.create_audio_asset.return_value = "new-asset"

    result = service.change_volume("audio-1", 3.0)

    assert result == "new-asset"
    assert Path(original_audio.file_path).exists()


def test_change_speed_creates_new_asset(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    service.voice_service.get_audio.return_value = original_audio

    def fake_speed(source, speed, output_name=None):
        return create_output(output_name)

    editor.change_speed.side_effect = fake_speed
    service.voice_service.create_audio_asset.return_value = "new-asset"

    result = service.change_speed("audio-1", 1.2)

    assert result == "new-asset"
    assert Path(original_audio.file_path).exists()


def test_merge_audio_creates_new_asset(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    second_path = tmp_path / "second.wav"
    AudioSegment.silent(duration=1000).export(
        second_path,
        format="wav",
    )

    second_audio = MagicMock()
    second_audio.id = "audio-2"
    second_audio.project_id = "project-1"
    second_audio.script_id = "script-1"
    second_audio.language = "en"
    second_audio.file_path = str(second_path)
    second_audio.format = "wav"
    second_audio.voice_provider = "Piper"
    second_audio.voice_name = "Mike"

    service.voice_service.get_audio.side_effect = [
        original_audio,
        second_audio,
    ]

    def fake_merge(paths, output_name="merged.wav"):
        return create_output(output_name)

    editor.merge_audio.side_effect = fake_merge
    service.voice_service.create_audio_asset.return_value = "merged-asset"

    result = service.merge_audio(["audio-1", "audio-2"])

    assert result == "merged-asset"
    assert Path(original_audio.file_path).exists()
    assert second_path.exists()


def test_merge_rejects_different_projects(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    second_audio = MagicMock()
    second_audio.project_id = "different-project"
    second_audio.script_id = "script-1"
    second_audio.language = "en"

    service.voice_service.get_audio.side_effect = [
        original_audio,
        second_audio,
    ]

    with pytest.raises(ValueError, match="same project"):
        service.merge_audio(["audio-1", "audio-2"])


def test_edit_rejects_missing_audio(
    workflow,
):
    service, editor, storage, tmp_path = workflow

    service.voice_service.get_audio.return_value = None

    with pytest.raises(ValueError, match="not found"):
        service.trim_audio("missing-audio", 0, 1)


def test_edit_rejects_missing_source_file(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    original_audio.file_path = str(tmp_path / "missing.wav")
    service.voice_service.get_audio.return_value = original_audio

    with pytest.raises(FileNotFoundError):
        service.change_volume("audio-1", 2.0)


def test_merge_requires_two_audio_assets(workflow):
    service, editor, storage, tmp_path = workflow

    with pytest.raises(ValueError, match="At least two"):
        service.merge_audio(["audio-1"])


def test_merge_rejects_missing_audio_asset(
    workflow,
    original_audio,
):
    service, editor, storage, tmp_path = workflow

    service.voice_service.get_audio.side_effect = [
        original_audio,
        None,
    ]

    with pytest.raises(ValueError, match="not found"):
        service.merge_audio(["audio-1", "missing-audio"])
