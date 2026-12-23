
from typing import Optional

from sqlalchemy.orm import Session

from database.models.project import Project
from database.repositories.project_repository import ProjectRepository


class TopicService:
    def __init__(self, db: Session):
        self.repository = ProjectRepository(db)

    def create_project_from_topic(
        self,
        title: str,
        description: Optional[str] = None,
        language: str = "tr",
        script_length: str = "short",
    ) -> Project:
        if not isinstance(title, str) or not title.strip():
            raise ValueError("Konu başlığı boş olamaz.")

        if description is not None and not isinstance(description, str):
            raise ValueError("Açıklama metin olmalıdır.")

        if language not in ("tr", "en"):
            raise ValueError("Dil 'tr' veya 'en' olmalıdır.")

        if script_length not in ("short", "long"):
            raise ValueError("Metin uzunluğu 'short' veya 'long' olmalıdır.")

        return self.repository.create(
            title=title.strip(),
            description=description.strip() if description else None,
            topic=title.strip(),
            language=language,
            script_length=script_length,
        )

    def get_all_topics(self) -> list[Project]:
        return self.repository.get_all()

    def get_topic(self, topic_id: str) -> Optional[Project]:
        if not isinstance(topic_id, str) or not topic_id.strip():
            raise ValueError("Konu kimliği boş olamaz.")

        return self.repository.get_by_id(topic_id)

    def search_topics(self, keyword: str) -> list[Project]:
        if not isinstance(keyword, str) or not keyword.strip():
            raise ValueError("Arama kelimesi boş olamaz.")

        return self.repository.search(keyword.strip())

    def delete_topic(self, topic_id: str) -> bool:
        if not isinstance(topic_id, str) or not topic_id.strip():
            raise ValueError("Konu kimliği boş olamaz.")

        return self.repository.delete(topic_id)
