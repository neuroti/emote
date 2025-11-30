from openai import OpenAI
from backend.app.core.config import settings

client = OpenAI(api_key=settings.OPENAI_API_KEY)

def chat_completion(prompt: str,
                    model: str = "gpt-4o-mini",
                    max_tokens: int = 32,
                    temperature: float = 0.7) -> str:
    rsp = client.chat.completions.create(
        model=model,
        messages=[{"role": "user", "content": prompt}],
        max_tokens=max_tokens,
        temperature=temperature,
    )
    return rsp.choices[0].message.content.strip()
