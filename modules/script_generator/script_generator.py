
from database.models.research import Research
from database.models.script import ScriptLanguage, ScriptLengthType

from ai.gemini_client import GeminiClient
from modules.script_generator.prompts import get_script_prompt


class ScriptGenerator:
    def __init__(self, gemini_client=None):
        self.gemini_client = gemini_client or GeminiClient()

    def generate_script(
        self,
        research: Research,
        language: ScriptLanguage = ScriptLanguage.TURKISH,
        length_type: ScriptLengthType = ScriptLengthType.SHORT,
    ) -> str:

        if not isinstance(research, Research):
            raise ValueError("A valid research record is required.")

        if not research.title or not research.content:
            raise ValueError("Research title and content cannot be empty.")

        if not isinstance(language, ScriptLanguage):
            raise ValueError("Invalid script language.")

        if not isinstance(length_type, ScriptLengthType):
            raise ValueError("Invalid script length type.")

        prompt_template = get_script_prompt(
            language=language,
            length_type=length_type,
        )

        research_context = self._build_research_context(research)

        prompt = f"""
{prompt_template}

Aşağıda senaryoyu hazırlarken kullanman gereken araştırma bilgileri
ve kaynaklar bulunmaktadır.

ARAŞTIRMA BAŞLIĞI:
{research.title}

ARAŞTIRMA İÇERİĞİ:
{research.content}

KAYNAKLAR:
{research_context}

ÖNEMLİ:
- Araştırma içeriğini temel al.
- Kaynaklarda bulunmayan kesin bilgileri gerçekmiş gibi sunma.
- Çelişkili veya doğrulanmamış bilgileri kesin ifadelerle aktarma.
- Araştırma dışındaki konulara gereksiz yere sapma.

Şimdi senaryoyu oluştur.
"""

        result = self.gemini_client.generate_text(
            prompt=prompt,
            temperature=0.7,
            max_output_tokens=4096,
        )

        if not result or not result.strip():
            raise RuntimeError("Script generation returned an empty result.")

        return result.strip()

    @staticmethod
    def _build_research_context(research: Research) -> str:
        sources = research.sources or []

        if not sources:
            return "No additional sources were provided."

        formatted_sources = []

        for index, source in enumerate(sources, start=1):
            source_info = [
                f"Source {index}: {source.title}",
            ]

            if source.url:
                source_info.append(f"URL: {source.url}")

            if source.source_type:
                source_info.append(f"Type: {source.source_type}")

            if source.description:
                source_info.append(f"Description: {source.description}")

            formatted_sources.append("\n".join(source_info))

        return "\n\n".join(formatted_sources)
