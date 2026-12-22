
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey,
    Float,
)
from sqlalchemy.orm import relationship

from database.db import Base


# --------------------------------------------------
# AUDIO ASSET MODEL
# --------------------------------------------------

class AudioAsset(Base):

    __tablename__ = "audio_assets"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    project_id = Column(
        String(36),
        ForeignKey("projects.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    script_id = Column(
        String(36),
        ForeignKey("scripts.id", ondelete="RESTRICT"),
        nullable=False,
        index=True,
    )

    language = Column(
        String(5),
        nullable=False,
    )

    voice_provider = Column(
        String(100),
        nullable=True,
    )

    voice_name = Column(
        String(150),
        nullable=True,
    )

    file_path = Column(
        String(1000),
        nullable=False,
    )

    duration_seconds = Column(
        Float,
        nullable=True,
    )

    format = Column(
        String(20),
        nullable=False,
        default="mp3",
    )

    status = Column(
        String(30),
        nullable=False,
        default="completed",
    )

    notes = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    project = relationship(
    "Project",
    back_populates="audio_assets",
)

    script = relationship(
        "Script",
        back_populates="audio_assets",
    )

    def __repr__(self):
        return (
            f"<AudioAsset("
            f"language='{self.language}', "
            f"format='{self.format}', "
            f"status='{self.status}'"
            f")>"
        )
