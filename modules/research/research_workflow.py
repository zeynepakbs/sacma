
from sqlalchemy.orm import Session

from database.models.research import Research
from modules.research.research_generator import ResearchGenerator
from modules.research.research_service import ResearchService
from modules.research.providers.base_search_provider import BaseSearchProvider
from modules.research.providers.tavily_search_provider import (
    TavilySearchProvider,
)


class ResearchWorkflow:
    """
    Coordinates web research, AI research generation,
    and database storage.
    """

    def __init__(
        self,
        db: Session,
        generator=None,
        search_provider: BaseSearchProvider = None,
    ):
        self.research_service = ResearchService(db)
        self.generator = generator or ResearchGenerator()
        self.search_provider = search_provider

    def generate_and_save_research(
        self,
        project_id: str,
        topic: str,
        language: str = "tr",
        max_sources: int = 5,
    ) -> Research:

        if not isinstance(project_id, str) or not project_id.strip():
            raise ValueError("Project ID cannot be empty.")

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Research topic cannot be empty.")

        if language not in ("tr", "en"):
            raise ValueError("Unsupported research language.")

        if (
            not isinstance(max_sources, int)
            or isinstance(max_sources, bool)
            or not 1 <= max_sources <= 20
        ):
            raise ValueError(
                "Maximum sources must be an integer between 1 and 20."
            )

        clean_project_id = project_id.strip()
        clean_topic = topic.strip()

        # Generate the research text with Gemini.
        content = self.generator.generate_research(
            topic=clean_topic,
            language=language,
        )

        if not content or not content.strip():
            raise RuntimeError("Generated research is empty.")

        # Save the research before attaching its sources.
        research = self.research_service.create_research(
            project_id=clean_project_id,
            title=clean_topic,
            content=content.strip(),
        )

        # Search for real web sources.
        try:
            provider = self.search_provider or TavilySearchProvider()

            search_results = provider.search(
                query=clean_topic,
                max_results=max_sources,
            )

        except Exception:
            # Research remains usable even if web search fails.
            return research

        # Attach discovered sources to this research record.
        for result in search_results:
            try:
                self.research_service.add_source(
                    research_id=research.id,
                    title=result.title,
                    url=result.url,
                    source_type="web",
                    description=result.snippet,
                )
            except Exception:
                # One invalid source should not prevent other sources
                # from being attached.
                continue

        return research
