
from typing import Optional

from ai.gemini_client import GeminiClient
from modules.topic_generator.topic_prompts import get_topic_prompt


class TopicGenerator:
    def __init__(self, gemini_client: Optional[GeminiClient] = None):
        self.gemini_client = gemini_client or GeminiClient()

    def generate_topics(
        self,
        language: str = "tr",
        count: int = 10,
    ) -> str:
        if not isinstance(language, str) or language not in ("tr", "en"):
            raise ValueError("Dil 'tr' veya 'en' olmalıdır.")

        prompt = get_topic_prompt(
            language=language,
            count=count,
        )

        response = self.gemini_client.generate_text(
            prompt=prompt,
            temperature=0.8,
            max_output_tokens=8192,
        )

        if not response or not response.strip():
            raise RuntimeError("Gemini konu önerisi üretemedi.")

        return response.strip()
