
import pytest
from pathlib import Path
from pydub import AudioSegment

from modules.audio_editor.audio_editor_service import AudioEditorService



@pytest.fixture
def audio_file(tmp_path):
    import math
    import struct

    file_path = tmp_path / "test_audio.wav"

    sample_rate = 44100
    duration_seconds = 3
    frequency = 440
    amplitude = 10000

    samples = []

    for index in range(sample_rate * duration_seconds):
        value = amplitude * math.sin(
            2 * math.pi * frequency * index / sample_rate
        )
        samples.append(struct.pack("<h", int(value)))

    audio = AudioSegment(
        data=b"".join(samples),
        sample_width=2,
        frame_rate=sample_rate,
        channels=1,
    )

    audio.export(file_path, format="wav")

    return file_path



@pytest.fixture
def audio_service(tmp_path):
    return AudioEditorService(
        output_dir=str(tmp_path / "edited")
    )


def test_get_audio_info(audio_service, audio_file):
    info = audio_service.get_audio_info(str(audio_file))

    assert info["duration_seconds"] == 3.0
    assert info["channels"] == 1
    assert info["sample_rate"] == 44100
    assert info["format"] == "wav"


def test_trim_audio_success(audio_service, audio_file):
    original_duration = len(AudioSegment.from_file(audio_file))

    result = audio_service.trim_audio(
        file_path=str(audio_file),
        start_seconds=0.5,
        end_seconds=2.0,
    )

    assert result.exists()
    assert result.name == "test_audio_edited.wav"

    edited_audio = AudioSegment.from_file(result)

    assert len(edited_audio) == 1500
    assert len(AudioSegment.from_file(audio_file)) == original_duration


def test_trim_audio_with_custom_name(audio_service, audio_file):
    result = audio_service.trim_audio(
        file_path=str(audio_file),
        start_seconds=0,
        end_seconds=1,
        output_name="custom.wav",
    )

    assert result.name == "custom.wav"
    assert result.exists()


def test_trim_audio_rejects_negative_start(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.trim_audio(
            str(audio_file),
            -1,
            2,
        )


def test_trim_audio_rejects_invalid_time_range(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.trim_audio(
            str(audio_file),
            2,
            1,
        )


def test_trim_audio_rejects_end_after_duration(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.trim_audio(
            str(audio_file),
            0,
            5,
        )


def test_change_volume_success(audio_service, audio_file):
    original_audio = AudioSegment.from_file(audio_file)

    result = audio_service.change_volume(
        file_path=str(audio_file),
        volume_db=5,
    )

    assert result.exists()

    edited_audio = AudioSegment.from_file(result)

    assert len(edited_audio) == len(original_audio)
    assert edited_audio.dBFS > original_audio.dBFS


def test_change_volume_does_not_modify_original(
    audio_service,
    audio_file,
):
    original_audio = AudioSegment.from_file(audio_file)
    original_duration = len(original_audio)

    audio_service.change_volume(
        file_path=str(audio_file),
        volume_db=5,
    )

    unchanged_audio = AudioSegment.from_file(audio_file)

    assert len(unchanged_audio) == original_duration
    assert unchanged_audio.raw_data == original_audio.raw_data


def test_missing_audio_file(audio_service, tmp_path):
    missing_file = tmp_path / "missing.wav"

    with pytest.raises(FileNotFoundError):
        audio_service.get_audio_info(str(missing_file))


def test_export_rejects_different_extension(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.trim_audio(
            str(audio_file),
            0,
            1,
            output_name="edited.mp3",
        )


def test_export_rejects_path_in_output_name(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.trim_audio(
            str(audio_file),
            0,
            1,
            output_name="../edited.wav",
        )

def test_merge_audio_success(audio_service, audio_file, tmp_path):
    second_file = tmp_path / "second_audio.wav"

    second_audio = AudioSegment.silent(
        duration=2000,
        frame_rate=44100,
    )
    second_audio.export(second_file, format="wav")

    result = audio_service.merge_audio(
        file_paths=[
            str(audio_file),
            str(second_file),
        ],
    )

    assert result.exists()
    assert result.name == "merged.wav"

    merged_audio = AudioSegment.from_file(result)

    assert len(merged_audio) == 5000


def test_merge_audio_rejects_single_file(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.merge_audio([str(audio_file)])


def test_merge_audio_rejects_empty_list(audio_service):
    with pytest.raises(ValueError):
        audio_service.merge_audio([])


def test_merge_audio_rejects_invalid_output_extension(
    audio_service,
    audio_file,
):
    with pytest.raises(ValueError):
        audio_service.merge_audio(
            [str(audio_file), str(audio_file)],
            output_name="merged.txt",
        )


def test_change_speed_success(audio_service, audio_file):
    original_audio = AudioSegment.from_file(audio_file)

    result = audio_service.change_speed(
        file_path=str(audio_file),
        speed=2.0,
    )

    assert result.exists()

    edited_audio = AudioSegment.from_file(result)

    assert len(edited_audio) == 1500
    assert len(original_audio) == 3000


def test_change_speed_slows_audio(audio_service, audio_file):
    result = audio_service.change_speed(
        file_path=str(audio_file),
        speed=0.5,
    )

    edited_audio = AudioSegment.from_file(result)

    assert len(edited_audio) == 6000


def test_change_speed_rejects_zero(audio_service, audio_file):
    with pytest.raises(ValueError):
        audio_service.change_speed(
            str(audio_file),
            speed=0,
        )


def test_change_speed_rejects_excessive_speed(
    audio_service,
    audio_file,
):
    with pytest.raises(ValueError):
        audio_service.change_speed(
            str(audio_file),
            speed=3.0,
        )


def test_change_speed_rejects_invalid_type(
    audio_service,
    audio_file,
):
    with pytest.raises(ValueError):
        audio_service.change_speed(
            str(audio_file),
            speed="fast",
        )


def test_change_speed_does_not_modify_original(
    audio_service,
    audio_file,
):
    original_audio = AudioSegment.from_file(audio_file)
    original_data = original_audio.raw_data

    audio_service.change_speed(
        str(audio_file),
        speed=1.5,
    )

    unchanged_audio = AudioSegment.from_file(audio_file)

    assert unchanged_audio.raw_data == original_data
    assert len(unchanged_audio) == len(original_audio)

def test_merge_audio_does_not_overwrite_source(
    audio_file,
):
    original_data = audio_file.read_bytes()

    # Çıktı klasörünü kaynak dosyanın klasörüyle aynı yap.
    service = AudioEditorService(
        output_dir=str(audio_file.parent)
    )

    with pytest.raises(ValueError):
        service.merge_audio(
            file_paths=[
                str(audio_file),
                str(audio_file),
            ],
            output_name=audio_file.name,
        )

    # Orijinal dosyanın değişmediğini doğrula.
    assert audio_file.read_bytes() == original_data
