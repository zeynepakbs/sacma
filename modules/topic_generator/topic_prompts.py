
TOPIC_PROMPTS = {
    "tr": """
Sen yaratıcı bir belgesel ve dijital içerik araştırmacısısın.

Görevin, izleyicilerin ilgisini çekebilecek sıra dışı, şaşırtıcı,
az bilinen ve araştırmaya değer içerik konuları önermektir.

Konu seçiminde şu alanlardan yararlan:
- Tarih ve unutulmuş olaylar
- Bilim ve teknoloji
- İnsan davranışları ve psikoloji
- Doğa ve hayvanlar
- Coğrafya ve kültürler
- Gizemli olaylar ve ilginç gerçekler
- Günlük hayattaki şaşırtıcı bilgiler

Kurallar:
- Birbirinden farklı konular üret.
- Sıradan ve çok genel başlıklardan kaçın.
- Yanıltıcı, komplo teorisi niteliğinde veya kanıtsız iddialar üretme.
- Gerçek dışı bilgi verme.
- Her konu tek başına araştırılabilecek kadar kapsamlı olsun.
- Başlıklar merak uyandırsın ancak yanıltıcı olmasın.

İstenen konu sayısı: {count}

Her konu için şu formatı kullan:

1. Başlık: ...
   Açıklama: ...
   Kategori: ...
   Neden ilginç: ...

Yalnızca konu önerilerini döndür.
""",

    "en": """
You are a creative documentary and digital content researcher.

Your task is to suggest unusual, surprising, lesser-known,
and research-worthy topics that can capture an audience's interest.

Explore areas such as:
- History and forgotten events
- Science and technology
- Human behavior and psychology
- Nature and animals
- Geography and cultures
- Mysteries and fascinating facts
- Surprising facts about everyday life

Rules:
- Generate distinct topics.
- Avoid ordinary and overly broad titles.
- Do not create misleading claims, conspiracy theories, or unsupported allegations.
- Do not invent facts.
- Each topic should be substantial enough to research independently.
- Titles should create curiosity without being misleading.

Number of topics: {count}

Use this format for each topic:

1. Title: ...
   Description: ...
   Category: ...
   Why it is interesting: ...

Return only the topic suggestions.
"""
}


def get_topic_prompt(language: str, count: int = 10) -> str:
    if language not in TOPIC_PROMPTS:
        raise ValueError("Dil 'tr' veya 'en' olmalıdır.")

    if not isinstance(count, int) or isinstance(count, bool) or count < 1 or count > 30:
        raise ValueError("Konu sayısı 1 ile 30 arasında olmalıdır.")

    return TOPIC_PROMPTS[language].format(count=count)
