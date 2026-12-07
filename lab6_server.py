"""ЛР №6, вариант 4 (сервер): сервер тестирования (5 вопросов в случайном порядке)."""

import json
import random
import socket
import threading
import uuid

HOST = "127.0.0.1"
PORT = 50004

QUESTIONS = (
    {
        "id": 1,
        "question": "Какой тип данных в Python является неизменяемым?",
        "options": ["list (список)", "dict (словарь)", "tuple (кортеж)", "set (множество)"],
        "correct": 2,
    },
    {
        "id": 2,
        "question": "Какое ключевое слово используется для создания класса в Python?",
        "options": ["def", "class", "struct", "object"],
        "correct": 1,
    },
    {
        "id": 3,
        "question": "Какой модуль стандартной библиотеки Python используется для работы с SQLite?",
        "options": ["sqlite3", "pymysql", "json", "tkinter"],
        "correct": 0,
    },
    {
        "id": 4,
        "question": "Что возвращает функция len('Python')?",
        "options": ["5", "6", "7", "Ошибку TypeError"],
        "correct": 1,
    },
    {
        "id": 5,
        "question": "Какой метод добавляет один элемент в конец списка?",
        "options": ["insert()", "extend()", "append()", "push()"],
        "correct": 2,
    },
)

SESSIONS = {}
SESSIONS_LOCK = threading.Lock()


def build_verdict(score, total):
    """Сформировать итоговое заключение по результатам тестирования."""
    percent = round(score / total * 100) if total else 0
    if percent >= 90:
        grade = "Отлично (тест сдан)"
    elif percent >= 75:
        grade = "Хорошо (тест сдан)"
    elif percent >= 60:
        grade = "Удовлетворительно (тест сдан)"
    else:
        grade = "Неудовлетворительно (рекомендуется повторить материал)"
    return percent, grade


def public_question(item, index, total):
    """Вернуть вопрос без правильного ответа для отправки клиенту."""
    return {
        "index": index,
        "total": total,
        "question_id": item["id"],
        "question": item["question"],
        "options": list(item["options"]),
    }


def start_session():
    """Создать новую сессию тестирования со случайным порядком 5 вопросов."""
    order = random.sample(QUESTIONS, len(QUESTIONS))
    session_id = uuid.uuid4().hex
    with SESSIONS_LOCK:
        SESSIONS[session_id] = {
            "questions": order,
            "current": 0,
            "answers": [],
        }
    return {
        "ok": True,
        "session_id": session_id,
        "finished": False,
        "question": public_question(order[0], 1, len(order)),
    }


def submit_answer(session_id, answer_index):
    """Принять ответ пользователя и вернуть следующий вопрос или итоговое заключение."""
    if not isinstance(session_id, str) or not session_id:
        return {"ok": False, "error": "Не указан идентификатор сессии."}
    if isinstance(answer_index, bool) or not isinstance(answer_index, int):
        return {"ok": False, "error": "Номер выбранного варианта должен быть целым числом."}

    with SESSIONS_LOCK:
        session = SESSIONS.get(session_id)
        if session is None:
            return {"ok": False, "error": "Сессия тестирования не найдена или уже завершена."}

        idx = session["current"]
        questions = session["questions"]
        question_obj = questions[idx]
        if not 0 <= answer_index < len(question_obj["options"]):
            return {"ok": False, "error": "Выбран несуществующий вариант ответа."}

        is_correct = answer_index == question_obj["correct"]
        session["answers"].append(
            {
                "question": question_obj["question"],
                "chosen": question_obj["options"][answer_index],
                "correct_option": question_obj["options"][question_obj["correct"]],
                "is_correct": is_correct,
            }
        )
        session["current"] += 1

        if session["current"] < len(questions):
            next_item = questions[session["current"]]
            return {
                "ok": True,
                "session_id": session_id,
                "finished": False,
                "question": public_question(next_item, session["current"] + 1, len(questions)),
            }

        answers = list(session["answers"])
        del SESSIONS[session_id]

    score = sum(1 for item in answers if item["is_correct"])
    total = len(answers)
    percent, verdict = build_verdict(score, total)
    return {
        "ok": True,
        "session_id": session_id,
        "finished": True,
        "score": score,
        "total": total,
        "percent": percent,
        "verdict": verdict,
        "details": answers,
    }


def process_request(request):
    """Разобрать запрос клиента и вернуть ответ."""
    if not isinstance(request, dict):
        return {"ok": False, "error": "Запрос должен быть JSON-объектом."}
    action = request.get("action")
    if action == "start":
        return start_session()
    if action == "answer":
        return submit_answer(request.get("session_id"), request.get("answer_index"))
    return {"ok": False, "error": "Неизвестное действие. Ожидалось 'start' или 'answer'."}


def recv_line(conn):
    """Прочитать одну строку (до символа '\\n') из сокета."""
    chunks = []
    while True:
        data = conn.recv(4096)
        if not data:
            break
        chunks.append(data)
        if b"\n" in data:
            break
    raw = b"".join(chunks)
    if not raw:
        return ""
    line, _, _ = raw.partition(b"\n")
    return line.decode("utf-8")


def handle_client(conn, addr):
    """Обработать одно подключение клиента."""
    print(f"[Подключение] {addr[0]}:{addr[1]}")
    try:
        line = recv_line(conn)
        if not line:
            return
        try:
            request = json.loads(line)
        except json.JSONDecodeError:
            response = {"ok": False, "error": "Некорректный формат JSON."}
        else:
            response = process_request(request)
            if response.get("ok"):
                print(f"[Запрос] {addr[0]}:{addr[1]} | action={request.get('action')}")
        payload = (json.dumps(response, ensure_ascii=False) + "\n").encode("utf-8")
        conn.sendall(payload)
    except OSError as error:
        print(f"[Ошибка сети] {addr[0]}:{addr[1]}: {error}")
    finally:
        conn.close()


def run_server(host=HOST, port=PORT):
    """Запустить TCP-сервер тестирования."""
    server_socket = socket.socket(socket.AF_INET, socket.SOCK_STREAM)
    server_socket.setsockopt(socket.SOL_SOCKET, socket.SO_REUSEADDR, 1)
    server_socket.bind((host, port))
    server_socket.listen(5)
    print(f"Сервер тестирования запущен на {host}:{port}. Нажмите Ctrl+C для остановки.")
    try:
        while True:
            conn, addr = server_socket.accept()
            worker = threading.Thread(target=handle_client, args=(conn, addr), daemon=True)
            worker.start()
    except KeyboardInterrupt:
        print("\nСервер остановлен.")
    finally:
        server_socket.close()


if __name__ == "__main__":
    run_server()
