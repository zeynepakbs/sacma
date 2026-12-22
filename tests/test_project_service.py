
import pytest

from database.db import SessionLocal

from database.models.project import (
    ProjectLanguage,
    ScriptLength,
    ProjectStatus,
)

from modules.project_manager.project_service import ProjectService


def test_project_service():

    db = SessionLocal()

    try:
        service = ProjectService(db)

        # CREATE PROJECT
        project = service.create_project(
            title="ChronosAI Test",
            topic="World History",
            description="Project service test",
            language=ProjectLanguage.ENGLISH,
            script_length=ScriptLength.SHORT,
        )

        assert project.id is not None
        assert project.title == "ChronosAI Test"
        assert project.topic == "World History"
        assert project.language == ProjectLanguage.ENGLISH
        assert project.script_length == ScriptLength.SHORT
        assert project.status == ProjectStatus.DRAFT

        # GET PROJECT
        retrieved_project = service.get_project(project.id)

        assert retrieved_project is not None
        assert retrieved_project.id == project.id

        # GET ALL PROJECTS
        projects = service.get_all_projects()

        assert any(item.id == project.id for item in projects)

        # UPDATE PROJECT
        updated_project = service.update_project(
            project.id,
            title="Updated ChronosAI",
            description="Updated description",
        )

        assert updated_project is not None
        assert updated_project.title == "Updated ChronosAI"
        assert updated_project.description == "Updated description"

        # UPDATE PROJECT STATUS
        status_updated_project = service.update_project(
            project.id,
            status=ProjectStatus.RESEARCHING,
        )

        assert status_updated_project is not None
        assert status_updated_project.status == ProjectStatus.RESEARCHING

        # SEARCH PROJECT
        search_results = service.search_projects("Updated ChronosAI")

        assert any(item.id == project.id for item in search_results)

        # VALIDATION TEST
        with pytest.raises(ValueError):
            service.create_project(
                title=" ",
                topic="World History",
            )

        with pytest.raises(ValueError):
            service.update_project(
                project.id,
                title=" ",
            )

        with pytest.raises(ValueError):
            service.update_project(
                project.id,
                unknown_field="invalid",
            )

        # DELETE PROJECT
        deleted = service.delete_project(project.id)

        assert deleted is True
        assert service.get_project(project.id) is None

        # DELETE NON-EXISTENT PROJECT
        assert service.delete_project(project.id) is False

    finally:
        db.close()
