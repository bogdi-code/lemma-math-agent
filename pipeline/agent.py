
from pipeline.solver import solve_problem, extract_math_data
from pipeline.checker import check_solution
from engine.checker import analyze_equation
from database.history import init_database, save_solution


def run_math_engine(solution):
    """
    Передаёт структурированные данные Solver в математический движок SymPy.
    """

    print("\n[3/3] Математический движок SymPy проверяет решение...\n")

    data = extract_math_data(solution)

    if data is None:
        return None, "Solver не предоставил корректные математические данные."

    try:
        result = analyze_equation(
            data["equation"],
            data["variable"],
            data["roots"]
        )

        return result, None

    except Exception as error:
        return None, str(error)


def run_agent(problem):
    """
    Запускает полный конвейер MathAgent:
    Solver → Checker → SymPy.
    """

    print("\n[1/3] Solver решает задачу...\n")

    solution = solve_problem(problem)

    print("\n[2/3] Checker проверяет решение...\n")

    report = check_solution(problem, solution)

    print("\n[3/3] SymPy проверяет математические данные...\n")

    math_result, math_error = run_math_engine(solution)

    result = {
        "problem": problem,
        "solution": solution,
        "report": report,
        "math_result": math_result,
        "math_error": math_error
    }

    # Сохраняем решение в историю
    init_database()
    save_solution(result)

    return result

