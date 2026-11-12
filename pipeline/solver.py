

import json
import re

from config import client, MODEL


def solve_problem(problem: str) -> str:
    """
    Получает условие задачи и возвращает подробное решение.
    """

    response = client.chat.completions.create(
        model=MODEL,
        messages=[
            {
                "role": "system",
                "content": (
                    "Ты математический решатель олимпиадного уровня. "
                    "Решай строго, подробно и обосновывай каждый шаг. "
                    "Не пропускай логические обоснования. "
                    "Проверяй вычисления и учитывай ограничения задачи."
                )
            },
            {
                "role": "user",
                "content": (
                    f"РЕШИ ЗАДАЧУ ПОДРОБНО:\n\n{problem}\n\n"
                    "Объясни используемые свойства, построй "
                    "логическое доказательство и обоснуй каждый шаг.\n\n"

                    "В КОНЦЕ ОТВЕТА добавь отдельный блок "
                    "с машинными данными в следующем формате:\n"
                    "<MATH_DATA>\n"
                    '{"equation": "x**2 - 9", "variable": "x", "roots": ["-3", "3"]}\n'
                    "</MATH_DATA>\n\n"

                    "Правила для блока:\n"
                    "1. equation — выражение, приравниваемое к нулю.\n"
                    "2. variable — имя переменной.\n"
                    "3. roots — найденные корни.\n"
                    "4. Используй блок только для уравнений с одной переменной.\n"
                    "5. Если задача не подходит, укажи null:\n"
                    "<MATH_DATA>\n"
                    '{"equation": null, "variable": null, "roots": []}\n'
                    "</MATH_DATA>\n"
                    "Не включай блок в математическое доказательство."
                )
            }
        ],
        max_tokens=8000,
        temperature=0.2
    )

    if not response.choices:
        raise ValueError(
            "OpenRouter не вернул ни одного варианта ответа."
        )

    choice = response.choices[0]
    message = choice.message
    result = message.content

    if not result:
        details = message.model_dump(exclude_none=True)

        raise ValueError(
            "Solver получил пустой текстовый ответ.\n"
            f"Причина завершения: {choice.finish_reason}\n"
            f"Данные сообщения: {details}"
        )

    return result.strip()


def extract_math_data(solution: str):
    """
    Извлекает структурированные математические данные
    из ответа Solver.
    """

    match = re.search(
        r"<MATH_DATA>\s*(.*?)\s*</MATH_DATA>",
        solution,
        re.DOTALL
    )

    if not match:
        return None

    try:
        data = json.loads(match.group(1))

        if not isinstance(data, dict):
            return None

        equation = data.get("equation")
        variable = data.get("variable")
        roots = data.get("roots")

        if equation is None:
            return None

        if not isinstance(equation, str):
            return None

        if not isinstance(variable, str):
            return None

        if not isinstance(roots, list):
            return None

        if not all(
            isinstance(root, (str, int, float))
            and not isinstance(root, bool)
            for root in roots
        ):
            return None

        return data

    except (json.JSONDecodeError, TypeError, ValueError):
        return None

