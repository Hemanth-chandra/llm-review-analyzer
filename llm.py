import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()
client = Groq(api_key=os.getenv("GROQ_API_KEY"))
MODEL = "openai/gpt-oss-120b"


def ask(prompt, system="You classify app reviews.", temperature=0.0):
    """LLM ki question pampi, answer + token count tirigi istundi."""
    r = client.chat.completions.create(
        model=MODEL,
        temperature=temperature,
        messages=[
            {"role": "system", "content": system},
            {"role": "user", "content": prompt},
        ],
    )
    answer = r.choices[0].message.content
    tokens = r.usage.prompt_tokens
    return answer, tokens