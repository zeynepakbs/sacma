
from ai.gemini_client import GeminiClient
from modules.research.research_prompts import get_research_prompt


class ResearchGenerator:
    """
    Generates preliminary research drafts using Gemini.
    """

    def __init__(self, gemini_client=None):
        self.gemini_client = gemini_client or GeminiClient()

    def generate_research(
        self,
        topic: str,
        language: str = "tr",
    ) -> str:

        if not isinstance(topic, str) or not topic.strip():
            raise ValueError("Research topic cannot be empty.")

        if not isinstance(language, str):
            raise ValueError("Research language must be a string.")

        prompt_template = get_research_prompt(language)

        prompt = f"""
{prompt_template}

ARAŞTIRILACAK KONU:
{topic.strip()}

Araştırmayı hazırla.
"""

        result = self.gemini_client.generate_text(
            prompt=prompt,
            temperature=0.5,
            max_output_tokens=8192,
        )

        if not result or not result.strip():
            raise RuntimeError("Research generation returned an empty result.")

        return result.strip()
