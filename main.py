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


# ---------- Experiment 3: tricky reviews x 3 system prompts ----------
reviews = [
    "Wow, only 2 hours late. Amazing service!",        # sarcasm
    "Good prices but the delivery was slow.",           # mixed
    "Not bad at all, delivery was quick.",              # double negative
    "App crashed twice but support fixed it fast.",     # mixed, resolved
    "Okay okay, nothing special.",                      # neutral
]

systems = {
    "A: no rules": "You are a helpful assistant.",
    "B: one word": "Classify the review. Answer with exactly one word: Positive, Negative, or Mixed.",
    "C: strict QA": "You are a strict QA analyst for a quick-commerce company. "
                    "Classify the review as Positive, Negative, or Mixed and give a 5-word reason.",
}

for name, system in systems.items():
    print(f"\n===== System prompt {name} =====")
    for review in reviews:
        answer, _ = ask(f"Review: {review}", system=system, temperature=0.0)
        print(f"- {review}\n  -> {answer}")
        time.sleep(3)  # free tier rate limit kosam, prathi call madhya 3 sec gap