
from typing import Optional

from sqlalchemy.orm import Session

from database.models.script import (
    Script,
    ScriptLanguage,
    ScriptLengthType,
)
from database.repositories.script_repository import ScriptRepository


class ScriptService:
    def __init__(self, db: Session):
        self.repository = ScriptRepository(db)

    def create_script(
        self,
        project_id: str,
        title: str,
        content: str,
        language: ScriptLanguage = ScriptLanguage.TURKISH,
        length_type: ScriptLengthType = ScriptLengthType.SHORT,
    ) -> Script:
        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("Project ID cannot be empty.")

        if not isinstance(title, str) or not title.strip():
            raise ValueError("Script title cannot be empty.")

        if not isinstance(content, str) or not content.strip():
            raise ValueError("Script content cannot be empty.")

        if not isinstance(language, ScriptLanguage):
            raise ValueError("Invalid script language.")

        if not isinstance(length_type, ScriptLengthType):
            raise ValueError("Invalid script length type.")

        return self.repository.create(
            project_id=project_id,
            title=title.strip(),
            content=content.strip(),
            language=language,
            length_type=length_type,
        )

    def get_script(self, script_id: str) -> Optional[Script]:
        if not isinstance(script_id, str) or not script_id.strip():
            return None

        return self.repository.get_by_id(script_id)

    def get_project_scripts(self, project_id: str) -> list[Script]:
        if not isinstance(project_id, str) or not project_id.strip():
            return []

        return self.repository.get_by_project(project_id)

    def get_current_script(
        self,
        project_id: str,
        language: ScriptLanguage,
        length_type: ScriptLengthType,
    ) -> Optional[Script]:
        if not isinstance(project_id, str) or not project_id.strip():
            return None

        if not isinstance(language, ScriptLanguage):
            raise ValueError("Invalid script language.")

        if not isinstance(length_type, ScriptLengthType):
            raise ValueError("Invalid script length type.")

        return self.repository.get_current(
            project_id=project_id,
            language=language,
            length_type=length_type,
        )

    def create_new_version(
        self,
        script_id: str,
        new_content: str,
        new_title: Optional[str] = None,
    ) -> Optional[Script]:
        if not isinstance(script_id, str) or not script_id.strip():
            return None

        if not isinstance(new_content, str) or not new_content.strip():
            raise ValueError("Script content cannot be empty.")

        if new_title is not None:
            if not isinstance(new_title, str) or not new_title.strip():
                raise ValueError("Script title cannot be empty.")

            new_title = new_title.strip()

        return self.repository.create_new_version(
            script_id=script_id,
            new_content=new_content.strip(),
            new_title=new_title,
        )

    def delete_script(self, script_id: str) -> bool:
        if not isinstance(script_id, str) or not script_id.strip():
            return False

        return self.repository.delete(script_id)

    def search_scripts(
        self,
        project_id: str,
        keyword: str,
    ) -> list[Script]:
        if not isinstance(project_id, str) or not project_id.strip():
            return []

        if not isinstance(keyword, str):
            raise ValueError("Search keyword must be a string.")

        return self.repository.search(
            project_id=project_id,
            keyword=keyword,
        )
