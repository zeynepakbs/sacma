
from typing import Optional

from sqlalchemy.orm import Session

from database.models.audio_asset import AudioAsset


class AudioAssetRepository:
    """
    Handles database operations for audio assets.
    """

    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------------------
    # CREATE AUDIO ASSET
    # --------------------------------------------------

    def create(
        self,
        project_id: str,
        script_id: str,
        language,
        voice_provider: str,
        voice_name: str,
        file_path: str,
        duration_seconds: Optional[float] = None,
        format: str = "mp3",
        status: str = "completed",
        notes: Optional[str] = None,
    ) -> AudioAsset:

        audio_asset = AudioAsset(
            project_id=project_id,
            script_id=script_id,
            language=language,
            voice_provider=voice_provider,
            voice_name=voice_name,
            file_path=file_path,
            duration_seconds=duration_seconds,
            format=format,
            status=status,
            notes=notes,
        )

        self.db.add(audio_asset)
        self.db.commit()
        self.db.refresh(audio_asset)

        return audio_asset

    # --------------------------------------------------
    # GET AUDIO ASSET BY ID
    # --------------------------------------------------

    def get_by_id(self, audio_id: str) -> Optional[AudioAsset]:

        return (
            self.db.query(AudioAsset)
            .filter(AudioAsset.id == audio_id)
            .first()
        )

    # --------------------------------------------------
    # GET AUDIO ASSETS BY PROJECT
    # --------------------------------------------------

    def get_by_project(self, project_id: str) -> list[AudioAsset]:

        return (
            self.db.query(AudioAsset)
            .filter(AudioAsset.project_id == project_id)
            .order_by(AudioAsset.created_at.desc())
            .all()
        )

    # --------------------------------------------------
    # GET AUDIO ASSETS BY SCRIPT
    # --------------------------------------------------

    def get_by_script(self, script_id: str) -> list[AudioAsset]:

        return (
            self.db.query(AudioAsset)
            .filter(AudioAsset.script_id == script_id)
            .order_by(AudioAsset.created_at.desc())
            .all()
        )

    # --------------------------------------------------
    # UPDATE AUDIO ASSET
    # --------------------------------------------------

    def update(
        self,
        audio_id: str,
        **kwargs,
    ) -> Optional[AudioAsset]:

        audio_asset = self.get_by_id(audio_id)

        if audio_asset is None:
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

        for field, value in kwargs.items():
            if field in allowed_fields:
                setattr(audio_asset, field, value)

        self.db.commit()
        self.db.refresh(audio_asset)

        return audio_asset

    # --------------------------------------------------
    # DELETE AUDIO ASSET RECORD
    # --------------------------------------------------

    def delete(self, audio_id: str) -> bool:

        audio_asset = self.get_by_id(audio_id)

        if audio_asset is None:
            return False

        self.db.delete(audio_asset)
        self.db.commit()

        return True
