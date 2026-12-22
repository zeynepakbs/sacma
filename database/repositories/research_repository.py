
from typing import Optional

from sqlalchemy.orm import Session

from database.models.research import Research, Source


class ResearchRepository:
    """
    Handles research records and their sources.
    """

    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------------------
    # CREATE RESEARCH
    # --------------------------------------------------

    def create_research(
        self,
        project_id: str,
        title: str,
        content: str,
    ) -> Research:

        research = Research(
            project_id=project_id,
            title=title.strip(),
            content=content,
        )

        self.db.add(research)
        self.db.commit()
        self.db.refresh(research)

        return research

    # --------------------------------------------------
    # GET RESEARCH BY ID
    # --------------------------------------------------

    def get_research_by_id(
        self,
        research_id: str,
    ) -> Optional[Research]:

        return (
            self.db.query(Research)
            .filter(Research.id == research_id)
            .first()
        )

    # --------------------------------------------------
    # GET PROJECT RESEARCHES
    # --------------------------------------------------

    def get_by_project(
        self,
        project_id: str,
    ) -> list[Research]:

        return (
            self.db.query(Research)
            .filter(Research.project_id == project_id)
            .order_by(Research.created_at.desc())
            .all()
        )

    # --------------------------------------------------
    # UPDATE RESEARCH
    # --------------------------------------------------

    def update_research(
        self,
        research_id: str,
        **updates,
    ) -> Optional[Research]:

        research = self.get_research_by_id(research_id)

        if research is None:
            return None

        allowed_fields = {"title", "content"}

        for field, value in updates.items():
            if field in allowed_fields:
                if field == "title" and isinstance(value, str):
                    value = value.strip()

                setattr(research, field, value)

        self.db.commit()
        self.db.refresh(research)

        return research

    # --------------------------------------------------
    # DELETE RESEARCH
    # --------------------------------------------------

    def delete_research(self, research_id: str) -> bool:

        research = self.get_research_by_id(research_id)

        if research is None:
            return False

        self.db.delete(research)
        self.db.commit()

        return True

    # --------------------------------------------------
    # CREATE SOURCE
    # --------------------------------------------------

    def create_source(
        self,
        research_id: str,
        title: str,
        url: Optional[str] = None,
        source_type: Optional[str] = None,
        description: Optional[str] = None,
    ) -> Source:

        source = Source(
            research_id=research_id,
            title=title.strip(),
            url=url,
            source_type=source_type,
            description=description,
        )

        self.db.add(source)
        self.db.commit()
        self.db.refresh(source)

        return source

    # --------------------------------------------------
    # GET RESEARCH SOURCES
    # --------------------------------------------------

    def get_sources(
        self,
        research_id: str,
    ) -> list[Source]:

        return (
            self.db.query(Source)
            .filter(Source.research_id == research_id)
            .order_by(Source.created_at.desc())
            .all()
        )

    # --------------------------------------------------
    # DELETE SOURCE
    # --------------------------------------------------

    def delete_source(self, source_id: str) -> bool:

        source = (
            self.db.query(Source)
            .filter(Source.id == source_id)
            .first()
        )

        if source is None:
            return False

        self.db.delete(source)
        self.db.commit()

        return True
