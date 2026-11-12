
import base64

from config import client, VISION_MODEL


def recognize_image(image_bytes: bytes, mime_type: str) -> str:
    """
    Распознаёт математическую задачу на фотографии.
    Возвращает текст условия без решения.
    """

    allowed_types = ["image/png", "image/jpeg"]

    if mime_type not in allowed_types:
        raise ValueError("Неподдерживаемый формат изображения.")

    if not image_bytes:
        raise ValueError("Получено пустое изображение.")

    encoded_image = base64.b64encode(image_bytes).decode("utf-8")

    image_url = (
        f"data:{mime_type};base64,{encoded_image}"
    )

    response = client.chat.completions.create(
        model=VISION_MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты специалист по распознаванию математических задач. "
                    "Внимательно изучи изображение. "
                    "Точно перепиши условие задачи в текстовом виде. "
                    "Сохраняй математические символы, дроби, "
                    "степени, индексы и знаки. "
                    "Не решай задачу и не добавляй объяснений. "
                    "Если часть условия неразборчива, "
                    "обязательно укажи это."
                )
            },
            {
                "role": "user",
                "content": [
                    {
                        "type": "text",
                        "text": "Распознай математическую задачу на изображении."
                    },
                    {
                        "type": "image_url",
                        "image_url": {
                            "url": image_url
                        }
                    }
                ]
            }
        ],
        temperature=0.1,
        max_tokens=3000
    )

    if not response.choices:
        raise ValueError("Модель распознавания не вернула ответ.")

    message = response.choices[0].message
    result = message.content

    if not result:
        raise ValueError(
            "Модель распознавания вернула пустой ответ. "
            f"Причина: {response.choices[0].finish_reason}"
        )

    return result.strip()
