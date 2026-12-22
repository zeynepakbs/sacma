
from datetime import datetime, timezone
from uuid import uuid4

from sqlalchemy import (
    Column,
    String,
    Text,
    DateTime,
    ForeignKey,
)
from sqlalchemy.orm import relationship

from database.db import Base


class Research(Base):

    __tablename__ = "research"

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

    title = Column(
        String(300),
        nullable=False,
    )

    content = Column(
        Text,
        nullable=False,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    project = relationship(
        "Project",
        back_populates="research_records",
    )

    sources = relationship(
        "Source",
        back_populates="research",
        cascade="all, delete-orphan",
        passive_deletes=True,
    )

    def __repr__(self):
        return f"<Research(title='{self.title}')>"


class Source(Base):

    __tablename__ = "sources"

    id = Column(
        String(36),
        primary_key=True,
        default=lambda: str(uuid4()),
    )

    research_id = Column(
        String(36),
        ForeignKey("research.id", ondelete="CASCADE"),
        nullable=False,
        index=True,
    )

    title = Column(
        String(300),
        nullable=False,
    )

    url = Column(
        String(1000),
        nullable=True,
    )

    source_type = Column(
        String(50),
        nullable=True,
    )

    description = Column(
        Text,
        nullable=True,
    )

    created_at = Column(
        DateTime(timezone=True),
        nullable=False,
        default=lambda: datetime.now(timezone.utc),
    )

    research = relationship(
        "Research",
        back_populates="sources",
    )

    def __repr__(self):
        return f"<Source(title='{self.title}')>"
