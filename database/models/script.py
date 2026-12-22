
from datetime import datetime, timezone
from uuid import uuid4
import enum

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Integer,
    ForeignKey,
    Enum,
    Boolean,
)
from sqlalchemy.orm import relationship

from database.db import Base


# --------------------------------------------------
# SCRIPT ENUMS
# --------------------------------------------------

class ScriptLanguage(str, enum.Enum):
    TURKISH = "tr"
    ENGLISH = "en"


class ScriptLengthType(str, enum.Enum):
    SHORT = "short"
    LONG = "long"


# --------------------------------------------------
# SCRIPT MODEL
# --------------------------------------------------

class Script(Base):

    __tablename__ = "scripts"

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

    version = Column(
        Integer,
        nullable=False,
        default=1,
    )

    language = Column(
        Enum(ScriptLanguage),
        nullable=False,
    )

    length_type = Column(
        Enum(ScriptLengthType),
        nullable=False,
    )

    title = Column(
        String(300),
        nullable=False,
    )

    content = Column(
        Text,
        nullable=False,
    )

    word_count = Column(
        Integer,
        nullable=False,
        default=0,
    )

    is_current = Column(
        Boolean,
        nullable=False,
        default=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    project = relationship(
    "Project",
    back_populates="scripts",
)

    audio_assets = relationship(
        "AudioAsset",
        back_populates="script",
    )

    def __repr__(self):
        return (
            f"<Script("
            f"title='{self.title}', "
            f"version={self.version}, "
            f"language='{self.language.value}'"
            f")>"
        )
