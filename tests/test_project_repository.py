
from database.db import SessionLocal
from database.repositories.project_repository import ProjectRepository
from database.models.project import (
    ProjectLanguage,
    ScriptLength,
)


def test_project_repository():

    db = SessionLocal()

    try:
        repository = ProjectRepository(db)

        # CREATE
        project = repository.create(
            title="Test Project",
            topic="World History",
            description="Repository test",
            language=ProjectLanguage.TURKISH,
            script_length=ScriptLength.BOTH,
        )

        assert project.id is not None
        assert project.title == "Test Project"

        # GET BY ID
        found_project = repository.get_by_id(project.id)

        assert found_project is not None
        assert found_project.id == project.id

        # UPDATE
        updated_project = repository.update(
            project.id,
            title="Updated Test Project",
        )

        assert updated_project is not None
        assert updated_project.title == "Updated Test Project"

        # SEARCH
        results = repository.search("Updated Test")

        assert len(results) >= 1

        # DELETE
        deleted = repository.delete(project.id)

        assert deleted is True

        print("ProjectRepository test passed!")

    finally:
        db.close()
