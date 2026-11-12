
from dotenv import load_dotenv
from openai import OpenAI
import os

load_dotenv(".env")

api_key = os.getenv("OPENROUTER_API_KEY")

if not api_key:
    raise ValueError("API-ключ не найден")

client = OpenAI(
    base_url="https://openrouter.ai/api/v1",
    api_key=api_key
)

print("Отправляем задачу модели...")

try:
    response = client.chat.completions.create(
        model="openrouter/free",
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты математический решатель олимпиадного уровня. "
                    "Решай строго, подробно и обосновывай каждый шаг."
                )
            },
            {
                "role": "user",
                "content": (
                """В треугольнике ABC угол A равен 40°,
угол B равен 60°.

Биссектрисы углов A и B пересекаются
в точке I.

Найди угол AIB.

Реши задачу подробно:
1. Объясни, какие свойства биссектрис
используешь.
2. Построй логическое доказательство.
3. Обоснуй каждый шаг.
4. Не ограничивайся указанием ответа."""
                )
            }
        ],
        max_tokens=4000,
        temperature=0.2
    )

    print("\nОТВЕТ МОДЕЛИ:")
    print(response.model_dump_json(indent=2))

except Exception as error:
    print("\nОШИБКА:")
    print("Тип:", type(error).__name__)
    print("Сообщение:", error)
    print("Код:", getattr(error, "status_code", None))
    print("Подробности:", getattr(error, "body", None))
    print("Ответ сервера:", getattr(getattr(error, "response", None), "text", None))
