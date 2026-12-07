"""ЛР №4, вариант 4: графический интерфейс для списка книг."""

import tkinter as tk
from tkinter import messagebox, ttk

from lab3_task1 import Book, find_books_by_year


class BookApp:
    """Графический интерфейс для учёта и поиска книг."""

    FIELD_SPECS = (
        ("isbn", "ISBN"),
        ("title", "Название"),
        ("authors", "Авторы"),
        ("publisher", "Издательство"),
        ("year", "Год выпуска"),
        ("pages", "Количество страниц"),
        ("price", "Стоимость (руб.)"),
    )

    def __init__(self, root):
        self.root = root
        self.root.title("ЛР №4 — Книги (вариант 4)")
        self.root.geometry("1020x610")
        self.books = []
        self.fields = {}

        form = ttk.LabelFrame(root, text="Новая книга", padding=12)
        form.pack(fill="x", padx=12, pady=8)
        for row, (key, label) in enumerate(self.FIELD_SPECS):
            ttk.Label(form, text=label).grid(row=row, column=0, sticky="w", pady=2)
            field = ttk.Entry(form, width=50)
            field.grid(row=row, column=1, sticky="ew", padx=8, pady=2)
            self.fields[key] = field
        form.columnconfigure(1, weight=1)
        ttk.Button(form, text="Добавить", command=self.add_book).grid(
            row=len(self.FIELD_SPECS), column=1, sticky="e", pady=6
        )

        controls = ttk.LabelFrame(root, text="Просмотр и поиск", padding=12)
        controls.pack(fill="x", padx=12, pady=5)
        self.mode = tk.StringVar(value="all")
        ttk.Radiobutton(
            controls,
            text="Все книги",
            variable=self.mode,
            value="all",
            command=self.refresh,
        ).grid(row=0, column=0)
        ttk.Radiobutton(
            controls,
            text="Поиск по году выпуска",
            variable=self.mode,
            value="search",
            command=self.refresh,
        ).grid(row=0, column=1, padx=(8, 0))
        ttk.Label(controls, text="Год:").grid(row=0, column=2, padx=(18, 4))
        self.year_query = ttk.Entry(controls, width=8)
        self.year_query.grid(row=0, column=3)
        self.from_year = tk.BooleanVar(value=False)
        ttk.Checkbutton(
            controls,
            text="Начиная с этого года (>=)",
            variable=self.from_year,
        ).grid(row=0, column=4, padx=12)
        ttk.Button(controls, text="Показать", command=self.refresh).grid(row=0, column=5)

        columns = ("isbn", "title", "authors", "publisher", "year", "pages", "price")
        self.table = ttk.Treeview(root, columns=columns, show="headings", height=8)
        headers = (
            ("isbn", "ISBN", 120),
            ("title", "Название", 200),
            ("authors", "Авторы", 180),
            ("publisher", "Издательство", 150),
            ("year", "Год", 70),
            ("pages", "Страниц", 80),
            ("price", "Стоимость (руб.)", 120),
        )
        for key, title, width in headers:
            self.table.heading(key, text=title)
            self.table.column(key, width=width)
        self.table.pack(fill="both", expand=True, padx=12, pady=8)

        bottom = ttk.Frame(root, padding=(12, 0, 12, 12))
        bottom.pack(fill="x")
        ttk.Label(bottom, text="Книга для удаления:").pack(side="left")
        self.choice = ttk.Combobox(bottom, state="readonly", width=46)
        self.choice.pack(side="left", padx=8)
        ttk.Button(bottom, text="Удалить", command=self.delete_book).pack(side="left")
        ttk.Button(bottom, text="Выход", command=self.exit_app).pack(side="right")

    def exit_app(self):
        self.root.destroy()

    def add_book(self):
        try:
            book = Book(*(self.fields[key].get() for key, _ in self.FIELD_SPECS))
            if any(existing.isbn == book.isbn for existing in self.books):
                raise ValueError("Книга с таким ISBN уже есть.")
        except ValueError as error:
            messagebox.showerror("Ошибка", str(error))
            return

        self.books.append(book)
        for field in self.fields.values():
            field.delete(0, tk.END)
        self.update_choices()
        self.refresh()
        messagebox.showinfo("Готово", "Книга добавлена.")

    def delete_book(self):
        index = self.choice.current()
        if index < 0:
            messagebox.showwarning("Выбор книги", "Выберите книгу в выпадающем списке.")
            return
        removed = self.books.pop(index)
        self.update_choices()
        self.refresh()
        messagebox.showinfo("Готово", f"Удалена книга: {removed.title}")

    def update_choices(self):
        self.choice["values"] = [
            f"{book.isbn} — {book.title} ({book.year})" for book in self.books
        ]
        self.choice.set("")

    def refresh(self):
        if self.mode.get() == "search":
            try:
                shown = find_books_by_year(
                    self.books,
                    self.year_query.get(),
                    from_year=self.from_year.get(),
                )
            except ValueError as error:
                messagebox.showerror("Ошибка поиска", str(error))
                return
        else:
            shown = self.books

        self.table.delete(*self.table.get_children())
        for book in shown:
            self.table.insert(
                "",
                tk.END,
                values=(
                    book.isbn,
                    book.title,
                    book.authors,
                    book.publisher,
                    book.year,
                    book.pages,
                    f"{book.price:.2f}",
                ),
            )
        if self.mode.get() == "search" and not shown:
            messagebox.showinfo("Поиск", "Книги по указанному году выпуска не найдены.")


def main():
    root = tk.Tk()
    BookApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
