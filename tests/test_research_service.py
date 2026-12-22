
import pytest

from database.db import SessionLocal
from database.models.project import ProjectLanguage, ScriptLength
from modules.project_manager.project_service import ProjectService
from modules.research.research_service import ResearchService


def test_research_service():
    db = SessionLocal()

    try:
        project_service = ProjectService(db)
        research_service = ResearchService(db)

        project = project_service.create_project(
            title="Research Service Test",
            topic="Ancient History",
            language=ProjectLanguage.TURKISH,
            script_length=ScriptLength.SHORT,
        )

        research = research_service.create_research(
            project_id=project.id,
            title="Ancient Civilizations",
            content="Research content about ancient civilizations.",
        )

        assert research.id is not None
        assert research.title == "Ancient Civilizations"
        assert research.project_id == project.id

        retrieved = research_service.get_research(research.id)

        assert retrieved is not None
        assert retrieved.id == research.id

        project_research = research_service.get_project_research(project.id)

        assert any(item.id == research.id for item in project_research)

        updated = research_service.update_research(
            research.id,
            title="Updated Research",
            content="Updated research content.",
        )

        assert updated is not None
        assert updated.title == "Updated Research"
        assert updated.content == "Updated research content."

        source = research_service.add_source(
            research_id=research.id,
            title="History Source",
            url="https://example.com/history",
            source_type="web",
            description="Example research source",
        )

        assert source.id is not None
        assert source.research_id == research.id
        assert source.title == "History Source"

        sources = research_service.get_sources(research.id)

        assert len(sources) == 1
        assert sources[0].id == source.id

        assert research_service.delete_source(source.id) is True
        assert research_service.delete_source(source.id) is False

        with pytest.raises(ValueError):
            research_service.create_research(
                project_id=project.id,
                title=" ",
                content="Some content",
            )

        with pytest.raises(ValueError):
            research_service.update_research(
                research.id,
                title=" ",
            )

        with pytest.raises(ValueError):
            research_service.update_research(
                research.id,
                unknown_field="invalid",
            )

        assert research_service.delete_research(research.id) is True
        assert research_service.get_research(research.id) is None

        assert project_service.delete_project(project.id) is True

    finally:
        db.close()
