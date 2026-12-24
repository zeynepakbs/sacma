
from typing import Optional

from sqlalchemy.orm import Session

from database.models.project import (
    Project,
    ProjectLanguage,
    ScriptLength,
    ProjectStatus,
)
from database.repositories.project_repository import ProjectRepository
from modules.project_manager.project_storage import ProjectStorage


class ProjectService:
    """
    Handles project business logic and project-level storage.
    """

    def __init__(self, db: Session):
        self.repository = ProjectRepository(db)
        self.storage = ProjectStorage()

    # --------------------------------------------------
    # CREATE PROJECT
    # --------------------------------------------------

    def create_project(
        self,
        title: str,
        topic: str,
        description: Optional[str] = None,
        language: ProjectLanguage = ProjectLanguage.TURKISH,
        script_length: ScriptLength = ScriptLength.BOTH,
    ) -> Project:

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Project title cannot be empty.")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Project topic cannot be empty.")

        if not isinstance(language, ProjectLanguage):
            raise ValueError("Invalid project language.")

        if not isinstance(script_length, ScriptLength):
            raise ValueError("Invalid script length.")

        project = self.repository.create(
            title=title,
            topic=topic,
            description=description,
            language=language,
            script_length=script_length,
        )

        try:
            self.storage.create_project_directories(project.id)
        except Exception:
            self.repository.delete(project.id)
            raise

        return project

    # --------------------------------------------------
    # GET ALL PROJECTS
    # --------------------------------------------------

    def get_all_projects(self) -> list[Project]:
        return self.repository.get_all()

    # --------------------------------------------------
    # GET PROJECT BY ID
    # --------------------------------------------------

    def get_project(self, project_id: str) -> Optional[Project]:

        if not project_id or not isinstance(project_id, str):
            return None

        return self.repository.get_by_id(project_id)

    # --------------------------------------------------
    # UPDATE PROJECT
    # --------------------------------------------------

    def update_project(
        self,
        project_id: str,
        **updates,
    ) -> Optional[Project]:

        if not project_id or not isinstance(project_id, str):
            return None

        allowed_fields = {
            "title",
            "topic",
            "description",
            "language",
            "script_length",
            "status",
        }

        invalid_fields = set(updates) - allowed_fields

        if invalid_fields:
            raise ValueError(
                f"Unsupported project fields: {', '.join(sorted(invalid_fields))}"
            )

        if "title" in updates:
            title = updates["title"]

            if not isinstance(title, str) or not title.strip():
                raise ValueError("Project title cannot be empty.")

        if "topic" in updates:
            topic = updates["topic"]

            if not isinstance(topic, str) or not topic.strip():
                raise ValueError("Project topic cannot be empty.")

        if (
            "language" in updates
            and not isinstance(updates["language"], ProjectLanguage)
        ):
            raise ValueError("Invalid project language.")

        if (
            "script_length" in updates
            and not isinstance(updates["script_length"], ScriptLength)
        ):
            raise ValueError("Invalid script length.")

        if (
            "status" in updates
            and not isinstance(updates["status"], ProjectStatus)
        ):
            raise ValueError("Invalid project status.")

        return self.repository.update(project_id, **updates)

    # --------------------------------------------------
    # DELETE PROJECT
    # --------------------------------------------------

    def delete_project(self, project_id: str) -> bool:

        if not project_id or not isinstance(project_id, str):
            return False

        deleted = self.repository.delete(project_id)

        if deleted:
            self.storage.delete_project_directories(project_id)

        return deleted

    # --------------------------------------------------
    # SEARCH PROJECTS
    # --------------------------------------------------

    def search_projects(self, keyword: str) -> list[Project]:

        if not isinstance(keyword, str):
            raise ValueError("Search keyword must be a string.")

        return self.repository.search(keyword)
