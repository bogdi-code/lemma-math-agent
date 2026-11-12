from engine.checker import analyze_equation

result = analyze_equation(
    "x**2 - 9",
    "x",
    [3]
)

print(result)