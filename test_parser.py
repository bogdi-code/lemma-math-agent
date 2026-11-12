from engine.parser import parse_expression


tests = [
    "x**2 + 1",
    "__import__('os').system('calc')",
    "x//2"
]

for expression in tests:
    print(f"\nПроверяем: {expression}")

    try:
        result = parse_expression(expression)
        print("ПРИНЯТО:", result)

    except ValueError as error:
        print("ОТКЛОНЕНО:", error)