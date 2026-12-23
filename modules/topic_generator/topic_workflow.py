
from sqlalchemy.orm import Session

from database.models.project import Project
from modules.topic_generator.topic_generator import TopicGenerator
from modules.topic_generator.topic_service import TopicService


class TopicWorkflow:
    def __init__(
        self,
        db: Session,
        generator: TopicGenerator | None = None,
    ):
        self.service = TopicService(db)
        self.generator = generator or TopicGenerator()

    def generate_topics(
        self,
        language: str = "tr",
        count: int = 10,
    ) -> str:
        return self.generator.generate_topics(
            language=language,
            count=count,
        )

    def create_project_from_topic(
        self,
        title: str,
        description: str | None = None,
        language: str = "tr",
        script_length: str = "short",
    ) -> Project:
        return self.service.create_project_from_topic(
            title=title,
            description=description,
            language=language,
            script_length=script_length,
        )
