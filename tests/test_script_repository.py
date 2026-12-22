
from database.db import SessionLocal
from database.repositories.project_repository import ProjectRepository
from database.repositories.script_repository import ScriptRepository

from database.models.script import (
    ScriptLanguage,
    ScriptLengthType,
)


def test_script_repository():

    db = SessionLocal()

    try:
        project_repository = ProjectRepository(db)
        script_repository = ScriptRepository(db)

        # CREATE PROJECT
        project = project_repository.create(
            title="Script Test",
            topic="World History",
        )

        # CREATE SCRIPT
        script = script_repository.create(
            project_id=project.id,
            title="Roman Empire",
            content="The Roman Empire was one of the greatest empires.",
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        assert script.version == 1
        assert script.is_current is True
        assert script.word_count > 0

        # CREATE NEW VERSION
        new_script = script_repository.create_new_version(
            script_id=script.id,
            new_content="The Roman Empire shaped world history.",
        )

        assert new_script is not None
        assert new_script.version == 2
        assert new_script.is_current is True

        # CHECK OLD VERSION
        old_script = script_repository.get_by_id(script.id)

        assert old_script is not None
        assert old_script.is_current is False

        # GET CURRENT VERSION
        current_script = script_repository.get_current(
            project_id=project.id,
            language=ScriptLanguage.ENGLISH,
            length_type=ScriptLengthType.SHORT,
        )

        assert current_script is not None
        assert current_script.version == 2

        # DELETE PROJECT
        project_repository.delete(project.id)

        print("ScriptRepository test passed!")

    finally:
        db.close()
