"""ЛР 2, вариант 4, задание 2"""

import math
import re
from itertools import takewhile


NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


def choose(error, message, next_step):
    return {True: lambda: message, False: next_step}[error]()


def rectangle(a, b):
    return a * b


def triangle(base, height):
    return base * height / 2


def ellipse(a, b):
    return math.pi * a * b


def calculate_area(operation, texts):
    valid_texts = all(map(lambda text: NUMBER.fullmatch(text) is not None, texts))
    return choose(not valid_texts, "Ошибка: размер должен быть числом.",
                  lambda: check_numbers(operation, tuple(map(float, texts))))


def check_numbers(operation, numbers):
    valid = all(map(lambda value: math.isfinite(value) and value > 0, numbers))
    return choose(not valid, "Ошибка: размеры должны быть больше нуля.",
                  lambda: finish_area(operation, numbers))


def finish_area(operation, numbers):
    area = operation(*numbers)
    return choose(not math.isfinite(area), "Ошибка: площадь слишком велика.",
                  lambda: area)


def process_row(row):
    command, first, second = row
    command = str(command).strip().upper()
    first_text = str(first).strip().replace(",", ".")
    second_text = str(second).strip().replace(",", ".")
    operations = {
        "R": lambda: calculate_area(rectangle, (first_text, second_text)),
        "T": lambda: calculate_area(triangle, (first_text, second_text)),
        "E": lambda: calculate_area(ellipse, (first_text, second_text)),
    }
    return operations.get(command, lambda: "Ошибка: неизвестная команда " + command)()


def process_rows(columns):
    rows = zip(*columns)
    active = takewhile(lambda row: str(row[0]).strip().upper() != "Q", rows)
    return list(map(process_row, active))


def process_data(data):
    valid = (isinstance(data, (list, tuple)) and len(data) == 3
             and all(map(lambda part: isinstance(part, (list, tuple)), data)))
    return choose(not valid, "Ошибка: нужны три списка: команды и два размера.",
                  lambda: check_lengths(data))


def check_lengths(data):
    lengths = tuple(map(len, data))
    return choose(len(set(lengths)) != 1,
                  "Ошибка: три списка должны быть одинаковой длины.",
                  lambda: process_rows(data))


# Один список входных данных: команды, первые и вторые размеры.
# Запись после Q не обрабатывается. Замените данные для своей демонстрации.
data = [
    ["R", "T", "E", "Q", "R"],
    [3, 4, 2, 0, 100],
    [5, 6, 1, 0, 100],
]

print(process_data(data))
