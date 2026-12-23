
from pathlib import Path
from typing import Optional

from pydub import AudioSegment


class AudioEditorService:
    def __init__(self, output_dir: Optional[str] = None):
        self.output_dir = Path(
            output_dir or "storage/edited_audio"
        )
        self.output_dir.mkdir(parents=True, exist_ok=True)

    def _load_audio(self, file_path: str) -> AudioSegment:
        path = Path(file_path)

        if not path.exists():
            raise FileNotFoundError(
                f"Ses dosyası bulunamadı: {file_path}"
            )

        if not path.is_file():
            raise ValueError("Belirtilen yol bir dosya olmalıdır.")

        try:
            return AudioSegment.from_file(path)
        except Exception as error:
            raise ValueError(
                f"Ses dosyası okunamadı: {error}"
            ) from error

    def get_audio_info(self, file_path: str) -> dict:
        audio = self._load_audio(file_path)

        return {
            "duration_seconds": len(audio) / 1000,
            "channels": audio.channels,
            "sample_rate": audio.frame_rate,
            "frame_width": audio.sample_width,
            "format": Path(file_path).suffix.lstrip(".").lower(),
        }

    def trim_audio(
        self,
        file_path: str,
        start_seconds: float,
        end_seconds: float,
        output_name: Optional[str] = None,
    ) -> Path:
        audio = self._load_audio(file_path)

        if start_seconds < 0:
            raise ValueError("Başlangıç zamanı negatif olamaz.")

        if end_seconds <= start_seconds:
            raise ValueError(
                "Bitiş zamanı başlangıç zamanından büyük olmalıdır."
            )

        if end_seconds * 1000 > len(audio):
            raise ValueError(
                "Bitiş zamanı ses dosyasının süresini aşamaz."
            )

        trimmed_audio = audio[
            int(start_seconds * 1000):int(end_seconds * 1000)
        ]

        return self._export_audio(
            trimmed_audio,
            file_path,
            output_name,
        )

    def change_volume(
        self,
        file_path: str,
        volume_db: float,
        output_name: Optional[str] = None,
    ) -> Path:
        if (
            not isinstance(volume_db, (int, float))
            or isinstance(volume_db, bool)
        ):
            raise ValueError(
                "Ses seviyesi sayısal bir değer olmalıdır."
            )

        audio = self._load_audio(file_path)
        edited_audio = audio + volume_db

        return self._export_audio(
            edited_audio,
            file_path,
            output_name,
        )

    def merge_audio(
        self,
        file_paths: list[str],
        output_name: str = "merged.wav",
    ) -> Path:
        if not isinstance(file_paths, list) or len(file_paths) < 2:
            raise ValueError(
                "Birleştirmek için en az iki ses dosyası gereklidir."
            )

        combined_audio = AudioSegment.empty()

        for file_path in file_paths:
            audio = self._load_audio(file_path)
            combined_audio += audio

        output_file = Path(output_name)

        if output_file.name != output_name:
            raise ValueError(
                "Çıktı adı yalnızca dosya adı içermelidir."
            )

        if output_file.suffix.lower() not in (".wav", ".mp3"):
            raise ValueError("Desteklenmeyen çıktı formatı.")

        output_path = self.output_dir / output_file.name

        # Kaynak dosyaların üzerine yazılmasını engelle.
        for file_path in file_paths:
            if output_path.resolve() == Path(file_path).resolve():
                raise ValueError(
                    "Birleştirme işlemi kaynak ses dosyasının "
                    "üzerine yazamaz."
                )

        combined_audio.export(
            output_path,
            format=output_file.suffix.lstrip(".").lower(),
        )

        return output_path

    def change_speed(
        self,
        file_path: str,
        speed: float,
        output_name: Optional[str] = None,
    ) -> Path:
        if (
            not isinstance(speed, (int, float))
            or isinstance(speed, bool)
        ):
            raise ValueError("Hız sayısal bir değer olmalıdır.")

        if speed <= 0:
            raise ValueError("Hız sıfırdan büyük olmalıdır.")

        if speed < 0.5 or speed > 2.0:
            raise ValueError(
                "Hız 0.5 ile 2.0 arasında olmalıdır."
            )

        audio = self._load_audio(file_path)

        new_frame_rate = int(audio.frame_rate * speed)

        edited_audio = audio._spawn(
            audio.raw_data,
            overrides={"frame_rate": new_frame_rate},
        ).set_frame_rate(audio.frame_rate)

        return self._export_audio(
            edited_audio,
            file_path,
            output_name,
        )

    def _export_audio(
        self,
        audio: AudioSegment,
        original_path: str,
        output_name: Optional[str] = None,
    ) -> Path:
        original = Path(original_path)

        if output_name:
            output_file = Path(output_name)

            if output_file.name != output_name:
                raise ValueError(
                    "Çıktı adı yalnızca dosya adı içermelidir."
                )

            if output_file.suffix.lower() != original.suffix.lower():
                raise ValueError(
                    "Çıktı dosyasının uzantısı "
                    "orijinal dosyayla aynı olmalıdır."
                )
        else:
            output_file = Path(
                f"{original.stem}_edited{original.suffix}"
            )

        output_path = self.output_dir / output_file.name

        if output_path.resolve() == original.resolve():
            raise ValueError(
                "Orijinal ses dosyasının üzerine yazılamaz."
            )

        audio.export(
            output_path,
            format=original.suffix.lstrip(".").lower(),
        )

        return output_path
