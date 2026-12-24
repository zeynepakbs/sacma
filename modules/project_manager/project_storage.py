from pathlib import Path

from core.config import PROJECTS_DIR


class ProjectStorage:
    """Manages file storage for individual projects."""

    SUBDIRECTORIES = (
        "research",
        "scripts",
        "audio",
        "exports",
    )

    def __init__(self, projects_dir: Path = PROJECTS_DIR):
        self.projects_dir = Path(projects_dir)

    def get_project_dir(self, project_id: str) -> Path:
        if not project_id or not isinstance(project_id, str):
            raise ValueError("Invalid project ID.")

        return self.projects_dir / project_id

    def create_project_directories(self, project_id: str) -> Path:
        project_dir = self.get_project_dir(project_id)

        for directory in self.SUBDIRECTORIES:
            (project_dir / directory).mkdir(
                parents=True,
                exist_ok=True,
            )

        return project_dir

    def get_audio_dir(self, project_id: str) -> Path:
        return self.get_project_dir(project_id) / "audio"

    def get_script_dir(self, project_id: str) -> Path:
        return self.get_project_dir(project_id) / "scripts"

    def get_research_dir(self, project_id: str) -> Path:
        return self.get_project_dir(project_id) / "research"

    def get_export_dir(self, project_id: str) -> Path:
        return self.get_project_dir(project_id) / "exports"

    def delete_project_directories(self, project_id: str) -> bool:
        import shutil

        project_dir = self.get_project_dir(project_id)

        if not project_dir.exists():
            return False

        shutil.rmtree(project_dir)
        return True