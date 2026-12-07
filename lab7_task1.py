"""ЛР №7, вариант 4: приложение с базой данных «Книги»."""

import sqlite3
import tkinter as tk
from pathlib import Path
from tkinter import messagebox, ttk

DB_PATH = Path(__file__).resolve().parent / "books.db"

DEFAULT_AUTHORS = (
    "Марк Лутц",
    "Роберт Мартин",
    "Эрик Фримен",
    "Томас Кормен",
    "Лучано Рамальо",
)

DEFAULT_PUBLISHERS = (
    ("Питер", "Санкт-Петербург"),
    ("Вильямс", "Москва"),
    ("ДМК Пресс", "Москва"),
    ("БХВ-Петербург", "Санкт-Петербург"),
)

DEFAULT_BOOKS = (
    ("978-5-4461-1102-2", "Изучаем Python", "Марк Лутц", "Вильямс", 2021, 832, 2450.0),
    ("978-5-4461-0960-9", "Чистый код", "Роберт Мартин", "Питер", 2020, 464, 1590.0),
    ("978-5-97060-902-6", "Python. К вершинам мастерства", "Лучано Рамальо", "ДМК Пресс", 2022, 898, 2890.0),
    ("978-5-4461-1554-9", "Паттерны проектирования", "Эрик Фримен", "Питер", 2021, 656, 1980.0),
    ("978-5-9909446-1-9", "Алгоритмы: построение и анализ", "Томас Кормен", "Вильямс", 2019, 1328, 3400.0),
)


class BooksDB:
    """Работа с базой данных SQLite «Книги» (3 связанные таблицы)."""

    def __init__(self, db_path=DB_PATH):
        self.db_path = Path(db_path)
        first_creation = not self.db_path.exists()
        self.conn = sqlite3.connect(self.db_path)
        self.conn.execute("PRAGMA foreign_keys = ON")
        self._create_tables()
        self._seed_defaults(seed_books=first_creation)

    def _create_tables(self):
        self.conn.executescript(
            """
            CREATE TABLE IF NOT EXISTS authors (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                full_name TEXT NOT NULL UNIQUE
            );

            CREATE TABLE IF NOT EXISTS publishers (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                name TEXT NOT NULL UNIQUE,
                city TEXT NOT NULL
            );

            CREATE TABLE IF NOT EXISTS books (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                isbn TEXT NOT NULL UNIQUE,
                title TEXT NOT NULL,
                author_id INTEGER NOT NULL REFERENCES authors(id) ON DELETE RESTRICT,
                publisher_id INTEGER NOT NULL REFERENCES publishers(id) ON DELETE RESTRICT,
                year INTEGER NOT NULL CHECK (year BETWEEN 1450 AND 2100),
                pages INTEGER NOT NULL CHECK (pages > 0),
                price REAL NOT NULL CHECK (price >= 0)
            );
            """
        )
        self.conn.commit()

    def _seed_defaults(self, seed_books=False):
        cur = self.conn.cursor()
        cur.execute("SELECT COUNT(*) FROM authors")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO authors (full_name) VALUES (?)",
                [(name,) for name in DEFAULT_AUTHORS],
            )
        cur.execute("SELECT COUNT(*) FROM publishers")
        if cur.fetchone()[0] == 0:
            cur.executemany(
                "INSERT INTO publishers (name, city) VALUES (?, ?)",
                DEFAULT_PUBLISHERS,
            )
        self.conn.commit()

        if seed_books:
            cur.execute("SELECT COUNT(*) FROM books")
            if cur.fetchone()[0] == 0:
                authors = {name: auth_id for auth_id, name in self.get_authors()}
                publishers = {name: pub_id for pub_id, name in self.get_publishers()}
                for isbn, title, author_name, pub_name, year, pages, price in DEFAULT_BOOKS:
                    cur.execute(
                        """
                        INSERT INTO books (isbn, title, author_id, publisher_id, year, pages, price)
                        VALUES (?, ?, ?, ?, ?, ?, ?)
                        """,
                        (isbn, title, authors[author_name], publishers[pub_name], year, pages, price),
                    )
                self.conn.commit()

    def get_authors(self):
        cur = self.conn.execute("SELECT id, full_name FROM authors ORDER BY full_name")
        return cur.fetchall()

    def get_publishers(self):
        cur = self.conn.execute("SELECT id, name FROM publishers ORDER BY name")
        return cur.fetchall()

    def list_books(self, author_id=None, year_text=""):
        """Вернуть книги с понятными именами авторов и издательств без FK."""
        query = """
            SELECT
                b.id,
                b.isbn,
                b.title,
                a.full_name AS author_name,
                p.name || ' (' || p.city || ')' AS publisher_display,
                b.year,
                b.pages,
                b.price
            FROM books b
            JOIN authors a ON a.id = b.author_id
            JOIN publishers p ON p.id = b.publisher_id
        """
        conditions = []
        params = []
        if author_id is not None:
            conditions.append("b.author_id = ?")
            params.append(author_id)
        year_clean = str(year_text).strip()
        if year_clean:
            try:
                year_val = int(year_clean)
            except ValueError as error:
                raise ValueError("Год выпуска для фильтра должен быть целым числом.") from error
            conditions.append("b.year = ?")
            params.append(year_val)
        if conditions:
            query += " WHERE " + " AND ".join(conditions)
        query += " ORDER BY b.title, b.id"
        return self.conn.execute(query, params).fetchall()

    def add_book(self, isbn, title, author_id, publisher_id, year, pages, price):
        isbn = str(isbn).strip()
        title = str(title).strip()
        if not isbn or not title:
            raise ValueError("ISBN и название книги не могут быть пустыми.")
        if author_id is None or publisher_id is None:
            raise ValueError("Выберите автора и издательство.")
        try:
            year_val = int(str(year).strip())
            pages_val = int(str(pages).strip())
            price_val = float(str(price).strip().replace(",", "."))
        except ValueError as error:
            raise ValueError(
                "Год выпуска и количество страниц должны быть целыми числами, стоимость — числом."
            ) from error
        if not 1450 <= year_val <= 2100:
            raise ValueError("Год выпуска должен быть в диапазоне от 1450 до 2100.")
        if pages_val <= 0:
            raise ValueError("Количество страниц должно быть больше нуля.")
        if price_val < 0:
            raise ValueError("Стоимость не может быть отрицательной.")

        try:
            cur = self.conn.execute(
                """
                INSERT INTO books (isbn, title, author_id, publisher_id, year, pages, price)
                VALUES (?, ?, ?, ?, ?, ?, ?)
                """,
                (isbn, title, author_id, publisher_id, year_val, pages_val, price_val),
            )
            self.conn.commit()
            return cur.lastrowid
        except sqlite3.IntegrityError as error:
            if "UNIQUE" in str(error).upper():
                raise ValueError("Книга с таким ISBN уже есть в базе данных.") from error
            raise ValueError("Некорректные связанные данные (автор или издательство).") from error

    def delete_book(self, book_id):
        cur = self.conn.execute("DELETE FROM books WHERE id = ?", (book_id,))
        self.conn.commit()
        if cur.rowcount == 0:
            raise ValueError("Выбранная книга не найдена в базе данных.")

    def close(self):
        self.conn.close()


class BooksApp:
    """Графический интерфейс для базы данных «Книги»."""

    def __init__(self, root, db=None):
        self.root = root
        self.db = db if db is not None else BooksDB()
        self.root.title("ЛР №7 — База данных «Книги» (вариант 4)")
        self.root.geometry("1060x620")

        self.authors = self.db.get_authors()
        self.publishers = self.db.get_publishers()
        self.author_by_name = {name: auth_id for auth_id, name in self.authors}
        self.publisher_by_name = {name: pub_id for pub_id, name in self.publishers}
        self.book_ids_in_combo = []

        self._build_ui()
        self.refresh()
        self.root.protocol("WM_DELETE_WINDOW", self.exit_app)

    def _build_ui(self):
        form = ttk.LabelFrame(self.root, text="Добавление книги в базу данных", padding=12)
        form.pack(fill="x", padx=12, pady=(10, 6))

        ttk.Label(form, text="ISBN:").grid(row=0, column=0, sticky="w", pady=3)
        self.isbn_entry = ttk.Entry(form, width=22)
        self.isbn_entry.grid(row=0, column=1, sticky="ew", padx=(6, 16), pady=3)

        ttk.Label(form, text="Название:").grid(row=0, column=2, sticky="w", pady=3)
        self.title_entry = ttk.Entry(form, width=32)
        self.title_entry.grid(row=0, column=3, sticky="ew", padx=(6, 16), pady=3)

        ttk.Label(form, text="Автор:").grid(row=0, column=4, sticky="w", pady=3)
        self.author_combo = ttk.Combobox(
            form,
            values=list(self.author_by_name.keys()),
            state="readonly",
            width=22,
        )
        self.author_combo.grid(row=0, column=5, sticky="ew", padx=6, pady=3)
        if self.authors:
            self.author_combo.current(0)

        ttk.Label(form, text="Издательство:").grid(row=1, column=0, sticky="w", pady=3)
        self.publisher_combo = ttk.Combobox(
            form,
            values=list(self.publisher_by_name.keys()),
            state="readonly",
            width=22,
        )
        self.publisher_combo.grid(row=1, column=1, sticky="ew", padx=(6, 16), pady=3)
        if self.publishers:
            self.publisher_combo.current(0)

        num_frame = ttk.Frame(form)
        num_frame.grid(row=1, column=2, columnspan=3, sticky="ew", pady=3)
        ttk.Label(num_frame, text="Год:").pack(side="left")
        self.year_entry = ttk.Entry(num_frame, width=8)
        self.year_entry.pack(side="left", padx=(4, 14))
        ttk.Label(num_frame, text="Страниц:").pack(side="left")
        self.pages_entry = ttk.Entry(num_frame, width=8)
        self.pages_entry.pack(side="left", padx=(4, 14))
        ttk.Label(num_frame, text="Стоимость (руб.):").pack(side="left")
        self.price_entry = ttk.Entry(num_frame, width=10)
        self.price_entry.pack(side="left", padx=4)

        ttk.Button(form, text="Добавить книгу", command=self.add_book).grid(
            row=1, column=5, sticky="e", pady=3
        )
        form.columnconfigure(1, weight=1)
        form.columnconfigure(3, weight=2)
        form.columnconfigure(5, weight=1)

        filter_frame = ttk.LabelFrame(self.root, text="Фильтр отображения", padding=10)
        filter_frame.pack(fill="x", padx=12, pady=6)
        ttk.Label(filter_frame, text="Автор:").pack(side="left")
        self.filter_author = ttk.Combobox(
            filter_frame,
            values=["Все авторы", *self.author_by_name.keys()],
            state="readonly",
            width=22,
        )
        self.filter_author.current(0)
        self.filter_author.pack(side="left", padx=(6, 16))
        self.filter_author.bind("<<ComboboxSelected>>", lambda _e: self.refresh())

        ttk.Label(filter_frame, text="Год выпуска:").pack(side="left")
        self.filter_year = ttk.Entry(filter_frame, width=10)
        self.filter_year.pack(side="left", padx=6)
        ttk.Button(filter_frame, text="Показать", command=self.refresh).pack(side="left", padx=4)
        ttk.Button(filter_frame, text="Сбросить", command=self.reset_filters).pack(side="left")

        columns = ("isbn", "title", "author", "publisher", "year", "pages", "price")
        table_frame = ttk.Frame(self.root, padding=(12, 4))
        table_frame.pack(fill="both", expand=True)
        self.table = ttk.Treeview(table_frame, columns=columns, show="headings", height=11)
        headers = (
            ("isbn", "ISBN", 130),
            ("title", "Название", 240),
            ("author", "Автор", 160),
            ("publisher", "Издательство", 190),
            ("year", "Год", 70),
            ("pages", "Страниц", 80),
            ("price", "Стоимость (руб.)", 115),
        )
        for key, title, width in headers:
            self.table.heading(key, text=title)
            self.table.column(key, width=width)
        scrollbar = ttk.Scrollbar(table_frame, orient="vertical", command=self.table.yview)
        self.table.configure(yscrollcommand=scrollbar.set)
        self.table.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self.table.bind("<<TreeviewSelect>>", self.on_table_select)

        bottom = ttk.Frame(self.root, padding=(12, 6, 12, 12))
        bottom.pack(fill="x")
        ttk.Label(bottom, text="Книга для удаления:").pack(side="left")
        self.delete_combo = ttk.Combobox(bottom, state="readonly", width=46)
        self.delete_combo.pack(side="left", padx=8)
        ttk.Button(bottom, text="Удалить", command=self.delete_book).pack(side="left")
        ttk.Button(bottom, text="Выход", command=self.exit_app).pack(side="right")

    def on_table_select(self, _event=None):
        selected = self.table.selection()
        if not selected:
            return
        book_id = int(selected[0])
        if book_id in self.book_ids_in_combo:
            self.delete_combo.current(self.book_ids_in_combo.index(book_id))

    def reset_filters(self):
        self.filter_author.current(0)
        self.filter_year.delete(0, tk.END)
        self.refresh()

    def refresh(self):
        selected_author = self.filter_author.get()
        author_id = self.author_by_name.get(selected_author)
        try:
            rows = self.db.list_books(
                author_id=author_id,
                year_text=self.filter_year.get(),
            )
        except ValueError as error:
            messagebox.showerror("Ошибка фильтра", str(error))
            return

        self.table.delete(*self.table.get_children())
        self.book_ids_in_combo = []
        combo_labels = []
        for book_id, isbn, title, author_name, publisher_display, year, pages, price in rows:
            self.table.insert(
                "",
                tk.END,
                iid=str(book_id),
                values=(
                    isbn,
                    title,
                    author_name,
                    publisher_display,
                    year,
                    pages,
                    f"{price:.2f}",
                ),
            )
            self.book_ids_in_combo.append(book_id)
            combo_labels.append(f"{isbn} — {title} ({author_name})")
        self.delete_combo["values"] = combo_labels
        self.delete_combo.set("")

    def add_book(self):
        author_id = self.author_by_name.get(self.author_combo.get())
        publisher_id = self.publisher_by_name.get(self.publisher_combo.get())
        try:
            self.db.add_book(
                isbn=self.isbn_entry.get(),
                title=self.title_entry.get(),
                author_id=author_id,
                publisher_id=publisher_id,
                year=self.year_entry.get(),
                pages=self.pages_entry.get(),
                price=self.price_entry.get(),
            )
        except ValueError as error:
            messagebox.showerror("Ошибка добавления", str(error))
            return

        for entry in (
            self.isbn_entry,
            self.title_entry,
            self.year_entry,
            self.pages_entry,
            self.price_entry,
        ):
            entry.delete(0, tk.END)
        self.refresh()
        messagebox.showinfo("Готово", "Книга добавлена в базу данных.")

    def delete_book(self):
        book_id = None
        combo_index = self.delete_combo.current()
        if combo_index >= 0:
            book_id = self.book_ids_in_combo[combo_index]
        else:
            selected = self.table.selection()
            if selected:
                book_id = int(selected[0])

        if book_id is None:
            messagebox.showwarning("Удаление", "Выберите книгу в таблице или в выпадающем списке.")
            return

        if not messagebox.askyesno("Подтверждение", "Удалить выбранную книгу из базы данных?"):
            return

        try:
            self.db.delete_book(book_id)
        except ValueError as error:
            messagebox.showerror("Ошибка удаления", str(error))
            return

        self.refresh()
        messagebox.showinfo("Готово", "Запись удалена.")

    def exit_app(self):
        self.db.close()
        self.root.destroy()


def main():
    root = tk.Tk()
    BooksApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
