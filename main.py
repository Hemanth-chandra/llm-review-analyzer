import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()  # .env nunchi key load chestundi
client = Groq(api_key=os.getenv("GROQ_API_KEY"))

review = "Delivery was super fast and the app is easy to use!"

response = client.chat.completions.create(
    model="openai/gpt-oss-120b",
    messages=[
        {"role": "system", "content": "You classify app reviews."},
        {"role": "user", "content": f"Is this review positive or negative? Answer in one word.\n\nReview: {review}"},
    ],
)
print(response.choices[0].message.content)