
from google import genai

from core.config import GEMINI_API_KEY


class GeminiClient:
    def __init__(self, model_name: str = "gemini-3.5-flash-lite"):
        if not GEMINI_API_KEY:
            raise ValueError(
                "GEMINI_API_KEY bulunamadı. .env dosyanı kontrol et."
            )

        self.client = genai.Client(api_key=GEMINI_API_KEY)
        self.model_name = model_name

    def generate_text(
        self,
        prompt: str,
        temperature: float = 0.7,
        max_output_tokens: int = 4096,
    ) -> str:
        if not prompt or not prompt.strip():
            raise ValueError("Prompt boş olamaz.")

        response = self.client.models.generate_content(
            model=self.model_name,
            contents=prompt,
            config={
                "temperature": temperature,
                "max_output_tokens": max_output_tokens,
            },
        )

        if not response.text:
            raise RuntimeError("Gemini boş bir yanıt döndürdü.")

        return response.text.strip()
