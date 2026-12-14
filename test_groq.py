
import os
from dotenv import load_dotenv
from groq import Groq

load_dotenv()

client = Groq(
    api_key=os.getenv("GROQ_API_KEY")
)

models = [
    "openai/gpt-oss-20b",
    "openai/gpt-oss-120b"
]

for model in models:

    try:
        print(f"\nTesting model: {model}")

        response = client.chat.completions.create(
            model=model,
            messages=[
                {"role": "user", "content": "Hello, how are you?"}
            ],
            max_completion_tokens=100
        )

        print("SUCCESS!")
        print("Active model:", model)
        print("Response:", response.choices[0].message.content)

        break

    except Exception as e:
        print("Failed:", str(e))

else:
    print("No available models found.")
