
from types import SimpleNamespace

import pytest
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

import database.models
from database.db import Base
from database.models.project import Project
from database.models.research import Research, Source
from modules.research.research_workflow import ResearchWorkflow


@pytest.fixture
def db_session(tmp_path):
    database_path = tmp_path / "integration_test.db"

    test_engine = create_engine(
        f"sqlite:///{database_path.as_posix()}",
        connect_args={"check_same_thread": False},
    )

    Base.metadata.create_all(bind=test_engine)

    TestingSessionLocal = sessionmaker(
        bind=test_engine,
        autocommit=False,
        autoflush=False,
        expire_on_commit=False,
    )

    session = TestingSessionLocal()

    try:
        yield session
    finally:
        session.close()
        Base.metadata.drop_all(bind=test_engine)
        test_engine.dispose()


class FakeResearchGenerator:
    def generate_research(self, topic, language):
        return (
            f"{topic} hakkında kapsamlı ve düzenli "
            f"araştırma metni. Dil: {language}"
        )


class FakeSearchProvider:
    def search(self, query, max_results=10):
        return [
            SimpleNamespace(
                title="Research Source One",
                url="https://example.com/source-one",
                snippet="First research source description.",
            ),
            SimpleNamespace(
                title="Research Source Two",
                url="https://example.org/source-two",
                snippet="Second research source description.",
            ),
        ]


def test_research_and_sources_are_saved_to_database(db_session):
    # 1. Create a real project in SQLite.
    project = Project(
        title="Research Integration Test",
        description="Integration test project",
        topic="Octopus intelligence",
    )

    db_session.add(project)
    db_session.commit()
    db_session.refresh(project)

    project_id = project.id

    # 2. Create workflow with fake external providers.
    workflow = ResearchWorkflow(
        db=db_session,
        generator=FakeResearchGenerator(),
        search_provider=FakeSearchProvider(),
    )

    # 3. Generate and save research.
    research = workflow.generate_and_save_research(
        project_id=project_id,
        topic="Octopus intelligence",
        language="en",
        max_sources=5,
    )

    # 4. Verify research exists in the database.
    saved_research = (
        db_session.query(Research)
        .filter_by(id=research.id)
        .one()
    )

    assert saved_research.project_id == project_id
    assert saved_research.title == "Octopus intelligence"
    assert "Octopus intelligence" in saved_research.content

    # 5. Verify sources exist in the database.
    saved_sources = (
        db_session.query(Source)
        .filter_by(research_id=research.id)
        .all()
    )

    assert len(saved_sources) == 2

    assert saved_sources[0].title == "Research Source One"
    assert saved_sources[0].url == (
        "https://example.com/source-one"
    )

    assert saved_sources[1].title == "Research Source Two"
    assert saved_sources[1].url == (
        "https://example.org/source-two"
    )

    # 6. Verify project-research relationship.
    saved_project = (
        db_session.query(Project)
        .filter_by(id=project_id)
        .one()
    )

    assert len(saved_project.research_records) == 1
    assert saved_project.research_records[0].id == research.id
