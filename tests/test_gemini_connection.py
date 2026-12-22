
from ai.gemini_client import GeminiClient


def test_real_gemini_connection():
    client = GeminiClient()

    response = client.generate_text(
        "Reply with exactly this text: CHRONOSAI_CONNECTION_OK",
        temperature=0,
        max_output_tokens=30,
    )

    print(f"\nGemini response: {response}")

    assert response.strip()
