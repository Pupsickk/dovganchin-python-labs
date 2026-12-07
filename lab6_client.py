"""ЛР №6, вариант 4 (клиент): графический интерфейс для прохождения тестирования."""

import json
import socket
import threading
import tkinter as tk
from tkinter import messagebox, scrolledtext, ttk

HOST = "127.0.0.1"
PORT = 50004


class QuizClientApp:
    """Клиентское окно Tkinter для получения вопросов и результатов теста с сервера."""

    def __init__(self, root):
        self.root = root
        self.root.title("ЛР №6 — Тестирование (Клиент, вариант 4)")
        self.root.geometry("760x580")

        self.session_id = None
        self.selected_option = tk.IntVar(value=-1)
        self.option_buttons = []

        top = ttk.Frame(root, padding=(12, 10, 12, 6))
        top.pack(fill="x")
        self.start_btn = ttk.Button(top, text="Начать тест", command=self.start_test)
        self.start_btn.pack(side="left")
        self.progress_var = tk.StringVar(value="Нажмите «Начать тест», чтобы получить вопросы")
        ttk.Label(top, textvariable=self.progress_var).pack(side="left", padx=14)
        ttk.Label(top, text=f"Сервер: {HOST}:{PORT}").pack(side="right")

        question_frame = ttk.LabelFrame(root, text="Текущий вопрос", padding=12)
        question_frame.pack(fill="x", padx=12, pady=6)
        self.question_var = tk.StringVar(value="Вопрос появится здесь после старта теста.")
        ttk.Label(
            question_frame,
            textvariable=self.question_var,
            wraplength=700,
            font=("Segoe UI", 11, "bold"),
        ).pack(anchor="w", pady=(0, 8))

        for index in range(4):
            rb = ttk.Radiobutton(
                question_frame,
                text=f"Вариант {index + 1}",
                variable=self.selected_option,
                value=index,
                state="disabled",
            )
            rb.pack(anchor="w", pady=3)
            self.option_buttons.append(rb)

        actions = ttk.Frame(root, padding=(12, 4))
        actions.pack(fill="x")
        self.answer_btn = ttk.Button(
            actions,
            text="Отправить ответ",
            command=self.send_answer,
            state="disabled",
        )
        self.answer_btn.pack(side="left")
        ttk.Button(actions, text="Выход", command=root.destroy).pack(side="right")

        result_frame = ttk.LabelFrame(root, text="Результаты тестирования", padding=10)
        result_frame.pack(fill="both", expand=True, padx=12, pady=(6, 4))
        self.result_text = scrolledtext.ScrolledText(
            result_frame, wrap=tk.WORD, height=10, font=("Segoe UI", 10), state="disabled"
        )
        self.result_text.pack(fill="both", expand=True)

        self.status_var = tk.StringVar(value="Готово к подключению")
        ttk.Label(root, textvariable=self.status_var, padding=(12, 4, 12, 10)).pack(fill="x")

    def set_result_text(self, text):
        self.result_text.config(state="normal")
        self.result_text.delete("1.0", tk.END)
        self.result_text.insert("1.0", text)
        self.result_text.config(state="disabled")

    def set_options_enabled(self, enabled):
        state = "normal" if enabled else "disabled"
        for rb in self.option_buttons:
            rb.config(state=state)
        self.answer_btn.config(state=state)

    def start_test(self):
        self.set_result_text("")
        self.start_btn.config(state="disabled")
        self.set_options_enabled(False)
        self.status_var.set("Запрос вопросов у сервера...")
        self._send_async({"action": "start"})

    def send_answer(self):
        choice = self.selected_option.get()
        if choice < 0:
            messagebox.showwarning("Выбор ответа", "Выберите один из вариантов ответа.")
            return
        if not self.session_id:
            messagebox.showwarning("Тест не запущен", "Сначала нажмите «Начать тест».")
            return
        self.start_btn.config(state="disabled")
        self.set_options_enabled(False)
        self.status_var.set("Отправка ответа на сервер...")
        self._send_async(
            {
                "action": "answer",
                "session_id": self.session_id,
                "answer_index": choice,
            }
        )

    def _send_async(self, request):
        thread = threading.Thread(
            target=self._send_in_background, args=(request,), daemon=True
        )
        thread.start()

    def _send_in_background(self, request):
        try:
            with socket.socket(socket.AF_INET, socket.SOCK_STREAM) as sock:
                sock.settimeout(5)
                sock.connect((HOST, PORT))
                payload = (json.dumps(request, ensure_ascii=False) + "\n").encode("utf-8")
                sock.sendall(payload)

                chunks = []
                while True:
                    data = sock.recv(4096)
                    if not data:
                        break
                    chunks.append(data)
                    if b"\n" in data:
                        break
            raw = b"".join(chunks).decode("utf-8").strip()
            if not raw:
                raise ValueError("Сервер закрыл соединение без ответа.")
            response = json.loads(raw)
        except (OSError, ValueError, json.JSONDecodeError) as error:
            self.root.after(0, self._on_error, str(error))
            return

        self.root.after(0, self._on_response, response)

    def _on_response(self, response):
        self.start_btn.config(state="normal")
        if not response.get("ok"):
            error_msg = response.get("error", "Неизвестная ошибка сервера.")
            self.status_var.set("Ошибка сервера")
            messagebox.showerror("Ошибка сервера", error_msg)
            return

        if not response.get("finished"):
            self.session_id = response["session_id"]
            q = response["question"]
            self.progress_var.set(f"Вопрос {q['index']} из {q['total']}")
            self.question_var.set(q["question"])
            self.selected_option.set(-1)
            for rb, option_text in zip(self.option_buttons, q["options"]):
                rb.config(text=option_text)
            self.set_options_enabled(True)
            self.status_var.set("Выберите ответ и нажмите «Отправить ответ»")
            return

        self.session_id = None
        self.set_options_enabled(False)
        self.progress_var.set("Тестирование завершено")
        self.question_var.set("Все вопросы пройдены. Можно начать заново.")
        self.start_btn.config(text="Пройти тест заново")
        self.status_var.set("Заключение получено от сервера")

        lines = [
            f"Результат: {response['score']} из {response['total']} ({response['percent']}%)",
            f"Заключение сервера: {response['verdict']}",
            "",
            "Разбор ответов:",
        ]
        for idx, item in enumerate(response.get("details", []), start=1):
            mark = "Верно" if item["is_correct"] else "Неверно"
            lines.append(f"{idx}. {item['question']}")
            lines.append(f"   Ваш ответ: {item['chosen']} [{mark}]")
            if not item["is_correct"]:
                lines.append(f"   Правильный ответ: {item['correct_option']}")
        self.set_result_text("\n".join(lines))
        messagebox.showinfo(
            "Итоги тестирования",
            f"Набрано баллов: {response['score']} из {response['total']} ({response['percent']}%)\n"
            f"Заключение: {response['verdict']}",
        )

    def _on_error(self, message):
        self.start_btn.config(state="normal")
        if self.session_id:
            self.set_options_enabled(True)
        self.status_var.set("Нет связи с сервером")
        messagebox.showerror(
            "Ошибка подключения",
            f"Не удалось связаться с сервером {HOST}:{PORT}.\n"
            f"Убедитесь, что сначала запущен lab6_server.py.\n\nДетали: {message}",
        )


def main():
    root = tk.Tk()
    QuizClientApp(root)
    root.mainloop()


if __name__ == "__main__":
    main()
