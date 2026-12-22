
from database.db import SessionLocal
from database.repositories.project_repository import ProjectRepository
from database.repositories.research_repository import ResearchRepository


def test_research_repository():

    db = SessionLocal()

    try:
        project_repository = ProjectRepository(db)
        research_repository = ResearchRepository(db)

        # CREATE PROJECT
        project = project_repository.create(
            title="Research Test",
            topic="Ancient History",
        )

        # CREATE RESEARCH
        research = research_repository.create_research(
            project_id=project.id,
            title="Ancient Rome",
            content="Research about Ancient Rome.",
        )

        assert research.id is not None

        # CREATE SOURCE
        source = research_repository.create_source(
            research_id=research.id,
            title="History Reference",
            url="https://example.com",
            source_type="website",
        )

        assert source.id is not None

        # GET SOURCES
        sources = research_repository.get_sources(research.id)

        assert len(sources) == 1
        assert sources[0].title == "History Reference"

        # GET PROJECT RESEARCHES
        researches = research_repository.get_by_project(project.id)

        assert len(researches) == 1

        # DELETE PROJECT
        project_repository.delete(project.id)

        print("ResearchRepository test passed!")

    finally:
        db.close()
