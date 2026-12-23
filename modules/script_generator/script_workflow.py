
from sqlalchemy.orm import Session

from database.models.script import Script, ScriptLanguage, ScriptLengthType
from database.repositories.research_repository import ResearchRepository

from modules.script_generator.script_generator import ScriptGenerator
from modules.script_generator.script_service import ScriptService


class ScriptWorkflow:
    """
    Coordinates research-based script generation and database storage.
    """

    def __init__(
        self,
        db: Session,
        generator=None,
    ):
        self.research_repository = ResearchRepository(db)
        self.script_service = ScriptService(db)
        self.generator = generator or ScriptGenerator()

    def generate_and_save_script(
        self,
        research_id: str,
        language: ScriptLanguage = ScriptLanguage.TURKISH,
        length_type: ScriptLengthType = ScriptLengthType.SHORT,
        title: str | None = None,
    ) -> Script:

        if not isinstance(research_id, str) or not research_id.strip():
            raise ValueError("Research ID cannot be empty.")

        if not isinstance(language, ScriptLanguage):
            raise ValueError("Invalid script language.")

        if not isinstance(length_type, ScriptLengthType):
            raise ValueError("Invalid script length type.")

        research = self.research_repository.get_research_by_id(
            research_id.strip()
        )

        if research is None:
            raise ValueError("Research record not found.")

        # Generate the script using the research and its sources.
        content = self.generator.generate_script(
            research=research,
            language=language,
            length_type=length_type,
        )

        if not content or not content.strip():
            raise RuntimeError("Generated script is empty.")

        # Save the generated script as a new database record.
        script_title = title.strip() if title else research.title

        return self.script_service.create_script(
            project_id=research.project_id,
            title=script_title,
            content=content,
            language=language,
            length_type=length_type,
        )
