
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv(".env")

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("API-ключ не найден в .env")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

print("Отправляем запрос Nemotron...")

try:
    response = client.chat.completions.create(
        model="nvidia/nemotron-3.5-super-vl:free",
        messages=[
            {
                "role": "user",
                "content": "Реши уравнение: 2x + 6 = 14. Покажи краткое решение."
            }
        ],
        max_tokens=300,
        temperature=0.2
    )

    print("\nОТВЕТ МОДЕЛИ:")
    print(response.choices[0].message.content)

except Exception as error:
    print("\nОШИБКА:")
    print(error)
