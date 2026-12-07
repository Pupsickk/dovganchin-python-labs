"""ЛР №5, вариант 4: работа с файлами и главное меню в GUI."""

import json
import tkinter as tk
from pathlib import Path
from tkinter import filedialog, messagebox

from lab3_task1 import Book
from lab4_task1 import BookApp


class BookFileApp(BookApp):
    """Окно из ЛР №4 с главным меню «Файл» и «Справка»."""

    def __init__(self, root):
        super().__init__(root)
        self.current_file = None
        self.unsaved = False
        self._build_menu()
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)
        self.update_title()

    def _build_menu(self):
        menubar = tk.Menu(self.root)

        file_menu = tk.Menu(menubar, tearoff=0)
        file_menu.add_command(label="Создать", command=self.new_file)
        file_menu.add_command(label="Открыть...", command=self.open_file)
        file_menu.add_command(label="Сохранить", command=self.save_file)
        file_menu.add_command(label="Сохранить как...", command=self.save_file_as)
        file_menu.add_separator()
        file_menu.add_command(label="Выход", command=self.exit_app)
        menubar.add_cascade(label="Файл", menu=file_menu)

        help_menu = tk.Menu(menubar, tearoff=0)
        help_menu.add_command(label="О разработчике", command=self.show_about)
        menubar.add_cascade(label="Справка", menu=help_menu)

        self.root.config(menu=menubar)

    def update_title(self):
        name = Path(self.current_file).name if self.current_file else "новый файл"
        mark = " *" if self.unsaved else ""
        self.root.title(f"ЛР №5 — Книги ({name}{mark})")

    def clear_form(self):
        for field in self.fields.values():
            field.delete(0, tk.END)
        self.year_query.delete(0, tk.END)
        self.mode.set("all")
        self.from_year.set(False)

    def confirm_unsaved(self):
        if not self.unsaved:
            return True
        answer = messagebox.askyesnocancel(
            "Несохранённые изменения",
            "Сохранить текущие изменения перед продолжением?",
        )
        if answer is None:
            return False
        if answer:
            return self.save_file()
        return True

    def add_book(self):
        before = len(self.books)
        super().add_book()
        if len(self.books) != before:
            self.unsaved = True
            self.update_title()

    def delete_book(self):
        before = len(self.books)
        super().delete_book()
        if len(self.books) != before:
            self.unsaved = True
            self.update_title()

    def new_file(self):
        if not self.confirm_unsaved():
            return
        self.books.clear()
        self.clear_form()
        self.current_file = None
        self.unsaved = False
        self.update_choices()
        self.refresh()
        self.update_title()

    def open_file(self):
        if not self.confirm_unsaved():
            return
        path = filedialog.askopenfilename(
            title="Открыть файл со списком книг",
            filetypes=[("JSON-файлы", "*.json"), ("Все файлы", "*.*")],
        )
        if not path:
            return
        try:
            with open(path, "r", encoding="utf-8") as file:
                raw_items = json.load(file)
            if not isinstance(raw_items, list):
                raise ValueError("Файл должен содержать JSON-список книг.")
            loaded = []
            seen_isbn = set()
            for item in raw_items:
                if not isinstance(item, dict):
                    raise ValueError("Каждая книга в файле должна быть словарём.")
                book = Book(
                    item.get("isbn", ""),
                    item.get("title", ""),
                    item.get("authors", ""),
                    item.get("publisher", ""),
                    item.get("year", ""),
                    item.get("pages", ""),
                    item.get("price", ""),
                )
                if book.isbn in seen_isbn:
                    raise ValueError(f"Повторяющийся ISBN книги: {book.isbn}")
                seen_isbn.add(book.isbn)
                loaded.append(book)
        except (OSError, json.JSONDecodeError, ValueError) as error:
            messagebox.showerror("Ошибка открытия", f"Не удалось прочитать файл:\n{error}")
            return

        self.books = loaded
        self.clear_form()
        self.current_file = path
        self.unsaved = False
        self.update_choices()
        self.refresh()
        self.update_title()
        messagebox.showinfo("Готово", f"Загружено книг: {len(self.books)}")

    def save_file(self):
        if not self.current_file:
            return self.save_file_as()
        return self._write_to_file(self.current_file)

    def save_file_as(self):
        path = filedialog.asksaveasfilename(
            title="Сохранить список книг как...",
            defaultextension=".json",
            filetypes=[("JSON-файлы", "*.json"), ("Все файлы", "*.*")],
        )
        if not path:
            return False
        return self._write_to_file(path)

    def _write_to_file(self, path):
        data = [
            {
                "isbn": book.isbn,
                "title": book.title,
                "authors": book.authors,
                "publisher": book.publisher,
                "year": book.year,
                "pages": book.pages,
                "price": book.price,
            }
            for book in self.books
        ]
        try:
            with open(path, "w", encoding="utf-8") as file:
                json.dump(data, file, ensure_ascii=False, indent=2)
        except OSError as error:
            messagebox.showerror("Ошибка сохранения", f"Не удалось записать файл:\n{error}")
            return False

        self.current_file = path
        self.unsaved = False
        self.update_title()
        messagebox.showinfo("Сохранено", f"Данные сохранены в файл:\n{path}")
        return True

    def show_about(self):
        messagebox.showinfo(
            "О разработчике",
            "Лабораторная работа № 5 (вариант 4)\n"
            "Тема: Работа с файлами и главным меню в GUI\n"
            "Приложение: Учёт книг (класс Book)\n\n"
            "Разработчик: Довганчин В.С., группа ИВТ-41",
        )

    def exit_app(self):
        if not self.confirm_unsaved():
            return
        if messagebox.askyesno("Выход", "Завершить работу программы?"):
            self.root.destroy()


def main():
    root = tk.Tk()
    BookFileApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
