
from datetime import datetime, timezone
from uuid import uuid4
from enum import Enum as PyEnum

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    Enum,
)
from sqlalchemy.orm import relationship

from database.db import Base


# --------------------------------------------------
# PROJECT ENUMS
# --------------------------------------------------

class ProjectLanguage(PyEnum):
    TURKISH = "tr"
    ENGLISH = "en"
    BOTH = "both"


class ScriptLength(PyEnum):
    SHORT = "short"
    LONG = "long"
    BOTH = "both"


class ProjectStatus(PyEnum):
    DRAFT = "draft"
    RESEARCHING = "researching"
    SCRIPT_READY = "script_ready"
    AUDIO_READY = "audio_ready"
    COMPLETED = "completed"


# --------------------------------------------------
# PROJECT MODEL
# --------------------------------------------------

class Project(Base):
    __tablename__ = "projects"

    # PRIMARY KEY
    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    # PROJECT INFORMATION
    title = Column(
        String(255),
        nullable=False,
    )

    description = Column(
        Text,
        nullable=True,
    )

    topic = Column(
        String(500),
        nullable=True,
    )

    # PROJECT SETTINGS
    language = Column(
        Enum(ProjectLanguage),
        nullable=False,
        default=ProjectLanguage.BOTH,
    )

    script_length = Column(
        Enum(ScriptLength),
        nullable=False,
        default=ScriptLength.BOTH,
    )

    status = Column(
        Enum(ProjectStatus),
        nullable=False,
        default=ProjectStatus.DRAFT,
    )

    # TIMESTAMPS
    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    updated_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
        onupdate=lambda: datetime.now(timezone.utc),
    )

    # --------------------------------------------------
    # RELATIONSHIPS
    # --------------------------------------------------

    research_records = relationship(
        "Research",
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    scripts = relationship(
        "Script",
        back_populates="project",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )
    audio_assets = relationship(
    "AudioAsset",
    back_populates="project",
    cascade="all, delete-orphan",
    passive_deletes=True,
)

    # --------------------------------------------------
    # REPRESENTATION
    # --------------------------------------------------

    def __repr__(self):
        return (
            f"<Project("
            f"id={self.id}, "
            f"title={self.title}, "
            f"status={self.status.value}"
            f")>"
        )
