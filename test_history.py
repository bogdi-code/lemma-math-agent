
from database.history import (
    init_database,
    save_solution,
    get_history,
    get_solution,
    delete_solution
)

print("1. Создаём базу данных...")
init_database()

print("2. Сохраняем тестовое решение...")

test_result = {
    "problem": "Решите уравнение x**2 - 9 = 0",
    "solution": "x**2 = 9, поэтому x = -3 или x = 3.",
    "report": "CORRECT",
    "math_result": {"complete": True},
    "math_error": None
}

solution_id = save_solution(test_result)

print("ID сохранённой записи:", solution_id)

print("\n3. Получаем историю...")
history = get_history()

for item in history:
    print(item["id"], item["problem"])

print("\n4. Открываем сохранённое решение...")
solution = get_solution(solution_id)

print(solution["solution"])

print("\n5. Удаляем тестовую запись...")
delete_solution(solution_id)

print("\nПроверка завершена!")
