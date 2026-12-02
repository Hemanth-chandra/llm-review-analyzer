import os
import time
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


# ---------- Experiment 4: fixed labels with definitions ----------
reviews = [
    "Wow, only 2 hours late. Amazing service!",        # sarcasm
    "Good prices but the delivery was slow.",           # mixed
    "Not bad at all, delivery was quick.",              # double negative
    "App crashed twice but support fixed it fast.",     # mixed, resolved
    "Okay okay, nothing special.",                      # neutral
]

system = """Classify the app review. Answer with exactly one word from this list:
Positive = clearly happy
Negative = clearly unhappy (including sarcasm)
Mixed = has both a clear positive and a clear negative point
Neutral = neither positive nor negative, just average or factual"""

for review in reviews:
    answer, _ = ask(f"Review: {review}", system=system, temperature=0.0)
    print(f"- {review}\n  -> {answer}")
    time.sleep(3)