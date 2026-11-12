import sympy as sp


def check_equation(equation, variable, value):
    """
    Проверяет, удовлетворяет ли значение уравнению.
    """

    try:
        result = equation.subs(variable, value)

        return {
            "success": sp.simplify(result) == 0,
            "result": str(result)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
def check_roots(equation, variable, roots):
    """
    Проверяет список найденных корней.
    """

    results = []

    for root in roots:
        result = check_equation(equation, variable, root)

        results.append({
            "root": str(root),
            "correct": result["success"]
        })

    return results
def check_identity(left, right):
    """
    Проверяет, тождественно ли равны два выражения.
    """

    try:
        difference = sp.simplify(left - right)

        return {
            "success": difference == 0,
            "difference": str(difference)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
def find_equation_roots(equation, variable):
    """
    Находит действительные решения уравнения.
    """

    try:
        solutions = sp.solveset(
            equation,
            variable,
            domain=sp.S.Reals
        )

        return {
            "success": True,
            "solutions": str(solutions)
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }
def check_completeness(equation, variable, roots):
    """
    Проверяет, все ли действительные корни найдены.
    """

    try:
        expected = sp.solveset(
            equation,
            variable,
            domain=sp.S.Reals
        )

        if not isinstance(expected, sp.FiniteSet):
            return {
                "success": False,
                "complete": None,
                "message": "Невозможно проверить полноту: множество решений не является конечным."
            }

        actual = sp.FiniteSet(*roots)

        return {
            "success": True,
            "complete": actual == expected,
            "expected": str(expected),
            "provided": str(actual)
        }

    except Exception as error:
        return {
            "success": False,
            "complete": None,
            "error": str(error)
        }
def analyze_equation(equation_text, variable_name, proposed_roots):
    """
    Комплексно проверяет уравнение и предложенные корни.
    """

    from engine.parser import parse_expression

    try:
        variable = sp.Symbol(variable_name)

        equation = parse_expression(
            equation_text,
            allowed_symbols=[variable_name]
        )

        roots = []

        for root in proposed_roots:
            parsed_root = parse_expression(
                str(root),
                allowed_symbols=[]
            )

            if parsed_root.free_symbols:
                raise ValueError("Корень должен быть числом.")

            if parsed_root.is_real is not True:
                raise ValueError("Корень должен быть действительным числом.")

            roots.append(parsed_root)

        return {
            "equation": equation_text,
            "found_roots": find_equation_roots(equation, variable),
            "individual_checks": check_roots(
                equation, variable, roots
            ),
            "completeness": check_completeness(
                equation, variable, roots
            )
        }

    except Exception as error:
        return {
            "success": False,
            "error": str(error)
        }