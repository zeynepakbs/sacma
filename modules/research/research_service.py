
from typing import Optional

from sqlalchemy.orm import Session

from database.models.research import Research, Source
from database.repositories.research_repository import ResearchRepository


class ResearchService:
    def __init__(self, db: Session):
        self.repository = ResearchRepository(db)

    def create_research(
        self,
        project_id: str,
        title: str,
        content: str,
    ) -> Research:
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("Project ID cannot be empty.")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Research title cannot be empty.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Research content cannot be empty.")

        return self.repository.create_research(
            project_id=project_id,
            title=title.strip(),
            content=content.strip(),
        )

    def get_research(self, research_id: str) -> Optional[Research]:
        if not isinstance(research_id, str) or not research_id.strip():
            return None

        return self.repository.get_research_by_id(research_id)

    def get_project_research(self, project_id: str) -> list[Research]:
        if not isinstance(project_id, str) or not project_id.strip():
            return []

        return self.repository.get_by_project(project_id)

    def update_research(
        self,
        research_id: str,
        **updates,
    ) -> Optional[Research]:
        if not isinstance(research_id, str) or not research_id.strip():
            return None

        allowed_fields = {"title", "content"}
        invalid_fields = set(updates) - allowed_fields

        if invalid_fields:
            raise ValueError(
                f"Unsupported research fields: {', '.join(sorted(invalid_fields))}"
            )

        if "title" in updates:
            title = updates["title"]

            if not isinstance(title, str) or not title.strip():
                raise ValueError("Research title cannot be empty.")

            updates["title"] = title.strip()

        if "content" in updates:
            content = updates["content"]

            if not isinstance(content, str) or not content.strip():
                raise ValueError("Research content cannot be empty.")

            updates["content"] = content.strip()

        return self.repository.update_research(research_id, **updates)

    def delete_research(self, research_id: str) -> bool:
        if not isinstance(research_id, str) or not research_id.strip():
            return False

        return self.repository.delete_research(research_id)

    def add_source(
        self,
        research_id: str,
        title: str,
        url: str,
        source_type: str = "web",
        description: Optional[str] = None,
    ) -> Source:
        if not isinstance(research_id, str) or not research_id.strip():
            raise ValueError("Research ID cannot be empty.")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Source title cannot be empty.")

        if not isinstance(url, str) or not url.strip():
            raise ValueError("Source URL cannot be empty.")

        if not isinstance(source_type, str) or not source_type.strip():
            raise ValueError("Source type cannot be empty.")

        return self.repository.create_source(
            research_id=research_id,
            title=title.strip(),
            url=url.strip(),
            source_type=source_type.strip(),
            description=description,
        )

    def get_sources(self, research_id: str) -> list[Source]:
        if not isinstance(research_id, str) or not research_id.strip():
            return []

        return self.repository.get_sources(research_id)

    def delete_source(self, source_id: str) -> bool:
        if not isinstance(source_id, str) or not source_id.strip():
            return False

        return self.repository.delete_source(source_id)
