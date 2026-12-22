
from typing import Optional

from sqlalchemy.orm import Session

from database.models.project import (
    Project,
    ProjectLanguage,
    ScriptLength,
    ProjectStatus,
)


class ProjectRepository:

    def __init__(self, db: Session):
        self.db = db

    def create(
        self,
        title: str,
        topic: str,
        description: Optional[str] = None,
        language: ProjectLanguage = ProjectLanguage.TURKISH,
        script_length: ScriptLength = ScriptLength.BOTH,
    ) -> Project:

        project = Project(
            title=title.strip(),
            topic=topic.strip(),
            description=description,
            language=language,
            script_length=script_length,
            status=ProjectStatus.DRAFT,
        )

        self.db.add(project)
        self.db.commit()
        self.db.refresh(project)

        return project

    def get_all(self) -> list[Project]:

        return (
            self.db.query(Project)
            .order_by(Project.updated_at.desc())
            .all()
        )

    def get_by_id(self, project_id: str) -> Optional[Project]:

        return (
            self.db.query(Project)
            .filter(Project.id == project_id)
            .first()
        )

    def update(
        self,
        project_id: str,
        **updates,
    ) -> Optional[Project]:

        project = self.get_by_id(project_id)

        if project is None:
            return None

        allowed_fields = {
            "title",
            "topic",
            "description",
            "language",
            "script_length",
            "status",
        }

        for field, value in updates.items():

            if field not in allowed_fields:
                continue

            if field in {"title", "topic"} and isinstance(value, str):
                value = value.strip()

            setattr(project, field, value)

        self.db.commit()
        self.db.refresh(project)

        return project

    def delete(self, project_id: str) -> bool:

        project = self.get_by_id(project_id)

        if project is None:
            return False

        self.db.delete(project)
        self.db.commit()

        return True

    def search(self, keyword: str) -> list[Project]:

        keyword = keyword.strip()

        if not keyword:
            return self.get_all()

        search_term = f"%{keyword}%"

        return (
            self.db.query(Project)
            .filter(
                (Project.title.ilike(search_term))
                | (Project.topic.ilike(search_term))
            )
            .order_by(Project.updated_at.desc())
            .all()
        )
