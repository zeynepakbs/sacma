
from typing import Optional

from sqlalchemy.orm import Session

from database.models.script import (
    Script,
    ScriptLanguage,
    ScriptLengthType,
)


class ScriptRepository:
    """
    Handles script creation, versioning and retrieval.
    """

    def __init__(self, db: Session):
        self.db = db

    # --------------------------------------------------
    # CREATE SCRIPT
    # --------------------------------------------------

    def create(
        self,
        project_id: str,
        title: str,
        content: str,
        language: ScriptLanguage,
        length_type: ScriptLengthType,
    ) -> Script:

        script = Script(
            project_id=project_id,
            title=title.strip(),
            content=content,
            language=language,
            length_type=length_type,
            word_count=len(content.split()),
            version=1,
            is_current=True,
        )

        self.db.add(script)
        self.db.commit()
        self.db.refresh(script)

        return script

    # --------------------------------------------------
    # GET BY ID
    # --------------------------------------------------

    def get_by_id(self, script_id: str) -> Optional[Script]:

        return (
            self.db.query(Script)
            .filter(Script.id == script_id)
            .first()
        )

    # --------------------------------------------------
    # GET PROJECT SCRIPTS
    # --------------------------------------------------

    def get_by_project(self, project_id: str) -> list[Script]:

        return (
            self.db.query(Script)
            .filter(Script.project_id == project_id)
            .order_by(Script.created_at.desc())
            .all()
        )

    # --------------------------------------------------
    # GET CURRENT SCRIPT
    # --------------------------------------------------

    def get_current(
        self,
        project_id: str,
        language: ScriptLanguage,
        length_type: ScriptLengthType,
    ) -> Optional[Script]:

        return (
            self.db.query(Script)
            .filter(
                Script.project_id == project_id,
                Script.language == language,
                Script.length_type == length_type,
                Script.is_current.is_(True),
            )
            .first()
        )

    # --------------------------------------------------
    # CREATE NEW VERSION
    # --------------------------------------------------

    def create_new_version(
        self,
        script_id: str,
        new_content: str,
        new_title: Optional[str] = None,
    ) -> Optional[Script]:

        old_script = self.get_by_id(script_id)

        if old_script is None:
            return None

        # Deactivate previous version.
        old_script.is_current = False

        # Determine next version number.
        latest_version = (
            self.db.query(Script)
            .filter(
                Script.project_id == old_script.project_id,
                Script.language == old_script.language,
                Script.length_type == old_script.length_type,
            )
            .order_by(Script.version.desc())
            .first()
        )

        next_version = latest_version.version + 1

        new_script = Script(
            project_id=old_script.project_id,
            title=(new_title or old_script.title).strip(),
            content=new_content,
            language=old_script.language,
            length_type=old_script.length_type,
            word_count=len(new_content.split()),
            version=next_version,
            is_current=True,
        )

        self.db.add(new_script)
        self.db.commit()
        self.db.refresh(new_script)

        return new_script

    # --------------------------------------------------
    # DELETE SCRIPT
    # --------------------------------------------------

    def delete(self, script_id: str) -> bool:

        script = self.get_by_id(script_id)

        if script is None:
            return False

        self.db.delete(script)
        self.db.commit()

        return True

    # --------------------------------------------------
    # SEARCH
    # --------------------------------------------------

    def search(
        self,
        project_id: str,
        keyword: str,
    ) -> list[Script]:

        keyword = keyword.strip()

        if not keyword:
            return self.get_by_project(project_id)

        search_term = f"%{keyword}%"

        return (
            self.db.query(Script)
            .filter(
                Script.project_id == project_id,
                Script.title.ilike(search_term),
            )
            .order_by(Script.created_at.desc())
            .all()
        )
