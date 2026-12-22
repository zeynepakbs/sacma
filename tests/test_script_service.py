
import pytest

from database.db import SessionLocal
from database.models.project import ProjectLanguage, ScriptLength
from database.models.script import ScriptLanguage, ScriptLengthType

from modules.project_manager.project_service import ProjectService
from modules.script_generator.script_service import ScriptService


def test_script_service():
    db = SessionLocal()

    try:
        project_service = ProjectService(db)
        script_service = ScriptService(db)

        project = project_service.create_project(
            title="Script Service Test",
            topic="Ancient Civilizations",
            language=ProjectLanguage.TURKISH,
            script_length=ScriptLength.SHORT,
        )

        script = script_service.create_script(
            project_id=project.id,
            title="First Script",
            content="This is the first script content.",
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        assert script.id is not None
        assert script.project_id == project.id
        assert script.title == "First Script"
        assert script.version == 1
        assert script.is_current is True

        retrieved = script_service.get_script(script.id)

        assert retrieved is not None
        assert retrieved.id == script.id

        project_scripts = script_service.get_project_scripts(project.id)

        assert any(item.id == script.id for item in project_scripts)

        current_script = script_service.get_current_script(
            project_id=project.id,
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        assert current_script is not None
        assert current_script.id == script.id

        new_version = script_service.create_new_version(
            script_id=script.id,
            new_content="This is the updated script content.",
            new_title="Updated Script",
        )

        assert new_version is not None
        assert new_version.id != script.id
        assert new_version.version == 2
        assert new_version.is_current is True
        assert new_version.title == "Updated Script"

        old_script = script_service.get_script(script.id)

        assert old_script is not None
        assert old_script.is_current is False
        assert old_script.content == "This is the first script content."

        current_script = script_service.get_current_script(
            project_id=project.id,
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        assert current_script is not None
        assert current_script.id == new_version.id

        search_results = script_service.search_scripts(
            project_id=project.id,
            keyword="Updated Script",
        )

        assert any(item.id == new_version.id for item in search_results)

        with pytest.raises(ValueError):
            script_service.create_script(
                project_id=project.id,
                title=" ",
                content="Some content",
            )

        with pytest.raises(ValueError):
            script_service.create_script(
                project_id=project.id,
                title="Valid title",
                content=" ",
            )

        with pytest.raises(ValueError):
            script_service.create_new_version(
                script_id=script.id,
                new_content=" ",
            )

        with pytest.raises(ValueError):
            script_service.create_script(
                project_id=project.id,
                title="Invalid language",
                content="Some content",
                language="invalid",
            )

        assert script_service.delete_script(new_version.id) is True
        assert script_service.delete_script(new_version.id) is False

        assert project_service.delete_project(project.id) is True

    finally:
        db.close()
