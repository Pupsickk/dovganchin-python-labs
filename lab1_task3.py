"""ЛР 1, вариант 4, задание 3"""

import math


def read_positive(label):
    value = float(input(label).replace(",", "."))
    if not math.isfinite(value) or value <= 0:
        raise ValueError("размер должен быть конечным числом больше нуля")
    return value


def main():
    while True:
        command = input("R - прямоугольник, T - треугольник, E - эллипс, Q - выход: ").strip().upper()
        if command == "Q":
            print("Работа завершена")
            break
        if command not in ("R", "T", "E"):
            print("Ошибка: неизвестная команда")
            continue
        try:
            first = read_positive("Основание / первая полуось: ")
            second = read_positive("Высота / вторая полуось: ")
            if command == "R":
                area = first * second
            elif command == "T":
                area = first * second / 2
            else:
                area = math.pi * first * second
            if not math.isfinite(area):
                raise ValueError("площадь слишком велика")
            print("Площадь:", area)
        except (ValueError, OverflowError) as error:
            print("Ошибка:", error)


if __name__ == "__main__":
    main()
