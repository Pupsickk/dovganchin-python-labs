"""ЛР 2, вариант 4, задание 1"""

import math
import re


NUMBER = re.compile(r"[+-]?(?:\d+(?:\.\d*)?|\.\d+)(?:[eE][+-]?\d+)?")


def choose(error, message, next_step):
    return {True: lambda: message, False: next_step}[error]()


def number_text(text):
    return NUMBER.fullmatch(text) is not None


def read_values():
    n_text = input("n (целое положительное): ").strip()
    m_text = input("m (не равно нулю): ").strip().replace(",", ".")
    x_text = input("x: ").strip().replace(",", ".")
    y_text = input("y: ").strip().replace(",", ".")
    valid = (n_text.isdecimal() and len(n_text) <= 3
             and all(map(number_text, (m_text, x_text, y_text))))
    return choose(not valid, "Ошибка: проверьте ввод n, m, x и y.",
                  lambda: calculate(int(n_text), float(m_text),
                                    float(x_text), float(y_text)))


def calculate(n, m, x, y):
    valid = (n > 0 and m != 0
             and all(map(math.isfinite, (m, x, y)))
             and abs(y) <= 1e150)
    return choose(not valid, "Ошибка: неподходящие или слишком большие данные.",
                  lambda: check_root(n, m, x, y))


def check_root(n, m, x, y):
    radicand = y * (math.sin(y * y) + math.cos(y) ** 2)
    return choose(radicand < 0 and n % 2 == 0,
                  "Ошибка: чётный корень из отрицательного числа.",
                  lambda: check_exponent(n, m, x, radicand))


def check_exponent(n, m, x, radicand):
    log_power = m * math.log(n)
    return choose(log_power > 700,
                  "Ошибка: степень n^m слишком велика.",
                  lambda: check_power(n, m, x, radicand, n ** m))


def check_power(n, m, x, radicand, exponent):
    invalid_domain = x < 0 and not exponent.is_integer()
    too_large = x != 0 and exponent * math.log(max(abs(x), 1)) - math.log(abs(m)) > 700
    return choose(invalid_domain or too_large,
                  "Ошибка: степень x^(n^m) недопустима или слишком велика.",
                  lambda: finish(n, m, x, radicand, exponent))


def finish(n, m, x, radicand, exponent):
    root = math.copysign(abs(radicand) ** (1 / n), radicand)
    result = root + x ** exponent / m
    return choose(not math.isfinite(result),
                  "Ошибка: результат выходит за диапазон чисел.",
                  lambda: "Результат: " + str(result))


print(read_values())
