import ast
import sympy as sp


ALLOWED_FUNCTIONS = {
    "sqrt": sp.sqrt,
    "sin": sp.sin,
    "cos": sp.cos,
    "tan": sp.tan,
    "log": sp.log,
    "exp": sp.exp,
    "Abs": sp.Abs
}

ALLOWED_OPERATORS = {
    ast.Add: lambda a, b: a + b,
    ast.Sub: lambda a, b: a - b,
    ast.Mult: lambda a, b: a * b,
    ast.Div: lambda a, b: a / b,
    ast.Pow: lambda a, b: a ** b
}


def parse_expression(expression, allowed_symbols=None):
    """
    Безопасно преобразует математическую строку в выражение SymPy.
    Не использует eval() или sympify() для исходного текста.
    """

    if not isinstance(expression, str) or len(expression) > 500:
        raise ValueError("Недопустимая длина выражения.")

    if allowed_symbols is None:
        allowed_symbols = ["x", "y", "z"]

    symbols = {
        name: sp.Symbol(name)
        for name in allowed_symbols
    }

    try:
        tree = ast.parse(expression, mode="eval")

        if len(list(ast.walk(tree))) > 100:
            raise ValueError("Слишком сложное выражение.")

        def convert(node):

            if isinstance(node, ast.Expression):
                return convert(node.body)

            if isinstance(node, ast.Constant):
                if isinstance(node.value, bool):
                    raise ValueError("Логические значения запрещены.")

                if isinstance(node.value, int):
                    return sp.Integer(node.value)

                if isinstance(node.value, float):
                    return sp.Rational(str(node.value))

                raise ValueError("Недопустимая константа.")

            if isinstance(node, ast.Name):
                if node.id not in symbols:
                    raise ValueError(
                        f"Неизвестная переменная: {node.id}"
                    )

                return symbols[node.id]

            if isinstance(node, ast.BinOp):
                operator = ALLOWED_OPERATORS.get(type(node.op))

                if operator is None:
                    raise ValueError("Недопустимая операция.")

                left = convert(node.left)
                right = convert(node.right)

                if isinstance(node.op, ast.Pow):
                    if right.is_number and abs(right) > 1000:
                        raise ValueError("Слишком большая степень.")

                return operator(left, right)

            if isinstance(node, ast.UnaryOp):
                value = convert(node.operand)

                if isinstance(node.op, ast.UAdd):
                    return value

                if isinstance(node.op, ast.USub):
                    return -value

                raise ValueError("Недопустимая операция.")

            if isinstance(node, ast.Call):
                if not isinstance(node.func, ast.Name):
                    raise ValueError("Недопустимый вызов функции.")

                function = ALLOWED_FUNCTIONS.get(node.func.id)

                if function is None:
                    raise ValueError("Функция не разрешена.")

                if node.keywords:
                    raise ValueError("Именованные аргументы запрещены.")

                return function(*(convert(arg) for arg in node.args))

            raise ValueError("Недопустимый элемент выражения.")

        return convert(tree)

    except (SyntaxError, TypeError, ValueError) as error:
        raise ValueError(f"Ошибка разбора выражения: {error}") from error