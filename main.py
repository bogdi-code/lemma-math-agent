
from pipeline.solver import solve_problem, extract_math_data
from pipeline.checker import check_solution
from engine.checker import analyze_equation


def run_math_engine(solution):
    """
    Передаёт структурированные данные Solver в математический движок SymPy.
    """

    print("\n[3/3] Математический движок SymPy проверяет решение...\n")

    data = extract_math_data(solution)

    if data is None:
        print("Solver не предоставил подходящие данные для SymPy.")
        print("Автоматическая математическая проверка пропущена.")
        return

    try:
        result = analyze_equation(
            data["equation"],
            data["variable"],
            data["roots"]
        )

        print("=" * 50)
        print("РЕЗУЛЬТАТ ПРОВЕРКИ SYMPY")
        print("=" * 50)

        print(result)

        completeness = result.get("completeness", {})

        if completeness.get("complete") is True:
            print("\nSymPy подтвердил найденные корни и их полноту.")

        elif completeness.get("complete") is False:
            print("\nВНИМАНИЕ: обнаружена ошибка в полноте решения.")

        else:
            print("\nПолноту решения автоматически подтвердить не удалось.")

    except Exception as error:
        print("\nОшибка математической проверки:")
        print(type(error).__name__)
        print(error)


def main():

    print("=" * 50)
    print("          MATH AGENT — ЛЕММА")
    print("=" * 50)

    problem = input("\nВведите математическую задачу:\n\n")

    if not problem.strip():
        print("Ошибка: условие задачи пустое.")
        return

    try:
        # ЭТАП 1. Решение задачи
        print("\n[1/3] Solver решает задачу...\n")

        solution = solve_problem(problem)

        print("=" * 50)
        print("РЕШЕНИЕ SOLVER")
        print("=" * 50)
        print(solution)

        # ЭТАП 2. Независимая проверка
        print("\n[2/3] Checker проверяет решение...\n")

        report = check_solution(problem, solution)

        print("=" * 50)
        print("ОТЧЁТ CHECKER")
        print("=" * 50)
        print(report)

        # ЭТАП 3. Математическая проверка
        run_math_engine(solution)

        print("\n" + "=" * 50)
        print("       ПРОВЕРКА ЗАВЕРШЕНА")
        print("=" * 50)

    except Exception as error:
        print("\nОШИБКА В РАБОТЕ АГЕНТА:")
        print(type(error).__name__)
        print(error)


if __name__ == "__main__":
    main()


