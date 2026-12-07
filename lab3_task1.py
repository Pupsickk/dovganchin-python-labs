"""ЛР №3, вариант 4: консольный список книг."""


class Book:
    """Книга с ISBN, названием, авторами, издательством, годом, страницами и стоимостью."""

    def __init__(self, *args):
        if len(args) != 7:
            raise ValueError(
                "Нужно указать ISBN, название, авторов, издательство, "
                "год выпуска, количество страниц и стоимость."
            )
        isbn, title, authors, publisher, year, pages, price = args
        self.isbn = str(isbn).strip()
        self.title = str(title).strip()
        self.authors = str(authors).strip()
        self.publisher = str(publisher).strip()
        if not all((self.isbn, self.title, self.authors, self.publisher)):
            raise ValueError("ISBN, название, авторы и издательство не могут быть пустыми.")

        try:
            self.year = int(str(year).strip())
            self.pages = int(str(pages).strip())
            self.price = float(str(price).strip().replace(",", "."))
        except ValueError as error:
            raise ValueError(
                "Год выпуска и количество страниц должны быть целыми числами, "
                "стоимость — числом."
            ) from error

        if not 1450 <= self.year <= 2100:
            raise ValueError("Год выпуска должен быть в диапазоне от 1450 до 2100.")
        if self.pages <= 0:
            raise ValueError("Количество страниц должно быть больше нуля.")
        if self.price < 0:
            raise ValueError("Стоимость не может быть отрицательной.")

    def __str__(self):
        return (
            f"ISBN: {self.isbn} | «{self.title}» | авторы: {self.authors} | "
            f"изд.: {self.publisher} | год: {self.year} | "
            f"стр.: {self.pages} | цена: {self.price:.2f} руб."
        )


def find_books_by_year(books, year_text, from_year=False):
    """Вернуть книги указанного года выпуска (или начиная с указанного года)."""
    raw = str(year_text).strip()
    if not raw:
        raise ValueError("Введите год выпуска для поиска.")
    try:
        target_year = int(raw)
    except ValueError as error:
        raise ValueError("Год выпуска должен быть целым числом.") from error
    if not 1450 <= target_year <= 2100:
        raise ValueError("Год выпуска должен быть в диапазоне от 1450 до 2100.")
    if from_year:
        return [book for book in books if book.year >= target_year]
    return [book for book in books if book.year == target_year]


def show_books(books):
    if not books:
        print("Список книг пуст.")
        return
    for number, book in enumerate(books, start=1):
        print(f"{number}. {book}")


def main():
    books = []
    while True:
        print(
            "\n1 — добавить  2 — удалить  3 — показать все  "
            "4 — поиск по году выпуска  0 — выход"
        )
        command = input("Выберите пункт: ").strip()
        if command == "0":
            print("Работа завершена.")
            break
        elif command == "1":
            prompts = (
                "ISBN",
                "Название",
                "Авторы",
                "Издательство",
                "Год выпуска",
                "Количество страниц",
                "Стоимость (руб.)",
            )
            values = [input(f"{label}: ") for label in prompts]
            try:
                book = Book(*values)
                if any(existing.isbn == book.isbn for existing in books):
                    print("Ошибка: книга с таким ISBN уже есть.")
                else:
                    books.append(book)
                    print("Книга добавлена.")
            except ValueError as error:
                print(f"Ошибка: {error}")
        elif command == "2":
            show_books(books)
            if books:
                try:
                    number = int(input("Номер книги для удаления: "))
                    if not 1 <= number <= len(books):
                        raise ValueError("Нет книги с таким номером.")
                    removed = books.pop(number - 1)
                    print(f"Удалена книга: {removed.title}")
                except ValueError as error:
                    print(f"Ошибка: {error}")
        elif command == "3":
            show_books(books)
        elif command == "4":
            try:
                matches = find_books_by_year(books, input("Год выпуска: "))
                show_books(matches)
            except ValueError as error:
                print(f"Ошибка: {error}")
        else:
            print("Ошибка: такого пункта меню нет.")


if __name__ == "__main__":
    main()
