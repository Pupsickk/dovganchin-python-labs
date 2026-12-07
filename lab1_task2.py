"""ЛР 1, вариант 4, задание 2"""


def read_element():
    kind = input("Тип (int / float / str / bool): ").strip().lower()
    value = input("Значение: ")
    if kind == "int":
        return int(value)
    if kind == "float":
        return float(value.replace(",", "."))
    if kind == "str":
        return value
    if kind == "bool":
        if value.strip().lower() not in ("true", "false", "1", "0"):
            raise ValueError("для bool введите True, False, 1 или 0")
        return value.strip().lower() in ("true", "1")
    raise ValueError("неизвестный тип")


def main():
    items = [12, "чай", -4, 2.5, "борщ", False, -9, "суп"]
    while True:
        print("\n1 Показать  2 Вставить  3 Удалить последний  4 Кортеж строк")
        print("5 Сумма отрицательных целых  6 Число букв  7 M2 - M1")
        print("8 Словарь: нечётные ключи  0 Выход")
        command = input("Пункт: ").strip()
        try:
            if command == "0":
                break
            elif command == "1":
                print(items)
            elif command == "2":
                position = int(input(f"Позиция для вставки (1..{len(items) + 1}): "))
                if not 1 <= position <= len(items) + 1:
                    raise ValueError("позиция вне списка")
                items.insert(position - 1, read_element())
                print("Добавлено:", items)
            elif command == "3":
                if not items:
                    raise ValueError("список пуст")
                print("Удалён последний элемент:", items.pop())
            elif command == "4":
                print(tuple(value for value in items if isinstance(value, str)))
            elif command == "5":
                print(sum(value for value in items
                          if type(value) is int and value < 0))
            elif command == "6":
                text = " ".join(map(str, items))
                print("Строка:", text)
                print("Букв:", sum(char.isalpha() for char in text))
            elif command == "7":
                raw = input("Элементы M1 через пробел: ").split()
                m1 = set()
                for token in raw:
                    if token.lower() in ("true", "false"):
                        m1.add(token.lower() == "true")
                    else:
                        try:
                            m1.add(int(token))
                        except ValueError:
                            try:
                                m1.add(float(token.replace(",", ".")))
                            except ValueError:
                                m1.add(token)
                m2 = set(items)
                print("M2 - M1:", m2 - m1)
            elif command == "8":
                data = dict(enumerate(items, start=1))
                for key, value in data.items():
                    if key % 2 == 1:
                        print(key, "->", value)
            else:
                print("Ошибка: неизвестная команда")
        except ValueError as error:
            print("Ошибка:", error)


if __name__ == "__main__":
    main()
