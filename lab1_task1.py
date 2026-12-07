"""ЛР 1, вариант 4, задание 1:"""

import math


def calculate(n, m, x, y):
    if n <= 0:
        raise ValueError("n должно быть положительным целым числом")
    if m == 0:
        raise ValueError("m не должно быть нулём")
    if not all(math.isfinite(value) for value in (m, x, y)):
        raise ValueError("x, y и m должны быть конечными числами")

    # Корень n-й степени из y * (sin(y²) + cos²(y)).
    radicand = y * (math.sin(y ** 2) + math.cos(y) ** 2)
    if radicand < 0 and n % 2 == 0:
        raise ValueError("корень чётной степени из отрицательного числа невозможен")
    root = math.copysign(abs(radicand) ** (1 / n), radicand)

    # Второе слагаемое: x в степени (n в степени m), делённое на m.
    exponent = n ** m
    if x < 0 and not exponent.is_integer():
        raise ValueError("отрицательное x нельзя возвести в дробную степень")
    if x == 0 and exponent < 0:
        raise ValueError("ноль нельзя возвести в отрицательную степень")
    result = root + x ** exponent / m
    if not math.isfinite(result):
        raise ValueError("результат выходит за допустимый диапазон")
    return result


def main():
    try:
        n = int(input("n (целое положительное): "))
        m = float(input("m (не равно нулю): ").replace(",", "."))
        x = float(input("x: ").replace(",", "."))
        y = float(input("y: ").replace(",", "."))
        print("Результат:", calculate(n, m, x, y))
    except (ValueError, OverflowError, ZeroDivisionError) as error:
        print("Ошибка:", error)


if __name__ == "__main__":
    main()
