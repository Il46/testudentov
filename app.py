import csv
import os
import tkinter as tk
from datetime import date
from tkinter import messagebox, ttk


QUESTIONS_FILE = "questions.csv"
RESULTS_FILE = "results.csv"
TEACHER_PASSWORD = "teacher"
TEST_DURATION_SECONDS = 15 * 60


def calculate_grade(percent):
    if percent >= 90:
        return 5
    if percent >= 75:
        return 4
    if percent >= 50:
        return 3
    return 2


def calculate_result(questions, answers):
    total_points = sum(question["points"] for question in questions)
    earned_points = 0
    correct_count = 0

    for index, question in enumerate(questions):
        if answers.get(index) == question["correct"]:
            correct_count += 1
            earned_points += question["points"]

    percent = round(earned_points / total_points * 100, 2) if total_points else 0.0
    return {
        "correct": correct_count,
        "incorrect": len(questions) - correct_count,
        "points": earned_points,
        "total_points": total_points,
        "percent": percent,
        "grade": calculate_grade(percent),
    }


def filter_results(results, search="", discipline="", grade=""):
    search = search.strip().casefold()
    discipline = discipline.strip().casefold()
    grade = grade.strip()

    filtered = []
    for result in results:
        full_name = result["full_name"].casefold()
        group = result["group"].casefold()
        result_discipline = result["discipline"].casefold()
        if search and search not in full_name and search not in group:
            continue
        if discipline and result_discipline != discipline:
            continue
        if grade and str(result["grade"]) != grade:
            continue
        filtered.append(result)
    return filtered


class DataStore:
    QUESTION_FIELDS = [
        "id",
        "text",
        "option1",
        "option2",
        "option3",
        "option4",
        "correct",
        "points",
    ]
    RESULT_FIELDS = [
        "full_name",
        "group",
        "discipline",
        "correct",
        "incorrect",
        "points",
        "total_points",
        "percent",
        "grade",
        "date",
    ]

    def __init__(self, questions_file=QUESTIONS_FILE, results_file=RESULTS_FILE):
        self.questions_file = questions_file
        self.results_file = results_file

    def load_questions(self):
        if not os.path.exists(self.questions_file):
            questions = self.default_questions()
            self.save_questions(questions)
            return questions

        questions = []
        try:
            with open(self.questions_file, "r", encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != self.QUESTION_FIELDS:
                    raise ValueError("Неверная структура файла вопросов.")
                for row in reader:
                    points = int(row["points"])
                    correct = int(row["correct"])
                    if points <= 0 or correct not in range(1, 5):
                        raise ValueError("Неверные баллы или номер правильного ответа.")
                    questions.append(
                        {
                            "id": row["id"],
                            "text": row["text"].strip(),
                            "options": [
                                row["option1"].strip(),
                                row["option2"].strip(),
                                row["option3"].strip(),
                                row["option4"].strip(),
                            ],
                            "correct": correct,
                            "points": points,
                        }
                    )
        except (OSError, csv.Error, TypeError, ValueError) as error:
            raise RuntimeError(f"Не удалось загрузить вопросы: {error}") from error
        return questions

    def save_questions(self, questions):
        try:
            with open(self.questions_file, "w", encoding="utf-8-sig", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=self.QUESTION_FIELDS)
                writer.writeheader()
                for question in questions:
                    writer.writerow(
                        {
                            "id": question["id"],
                            "text": question["text"],
                            "option1": question["options"][0],
                            "option2": question["options"][1],
                            "option3": question["options"][2],
                            "option4": question["options"][3],
                            "correct": question["correct"],
                            "points": question["points"],
                        }
                    )
        except (OSError, csv.Error, TypeError, ValueError) as error:
            raise RuntimeError(f"Не удалось сохранить вопросы: {error}") from error

    def load_results(self):
        if not os.path.exists(self.results_file):
            return []

        results = []
        try:
            with open(self.results_file, "r", encoding="utf-8-sig", newline="") as file:
                reader = csv.DictReader(file)
                if reader.fieldnames != self.RESULT_FIELDS:
                    raise ValueError("Неверная структура файла результатов.")
                for row in reader:
                    results.append(
                        {
                            "full_name": row["full_name"].strip(),
                            "group": row["group"].strip(),
                            "discipline": row["discipline"].strip(),
                            "correct": int(row["correct"]),
                            "incorrect": int(row["incorrect"]),
                            "points": int(row["points"]),
                            "total_points": int(row["total_points"]),
                            "percent": float(row["percent"]),
                            "grade": int(row["grade"]),
                            "date": row["date"].strip(),
                        }
                    )
        except (OSError, csv.Error, TypeError, ValueError) as error:
            raise RuntimeError(f"Не удалось загрузить результаты: {error}") from error
        return results

    def save_results(self, results):
        try:
            with open(self.results_file, "w", encoding="utf-8-sig", newline="") as file:
                writer = csv.DictWriter(file, fieldnames=self.RESULT_FIELDS)
                writer.writeheader()
                writer.writerows(results)
        except (OSError, csv.Error, TypeError, ValueError) as error:
            raise RuntimeError(f"Не удалось сохранить результаты: {error}") from error

    @staticmethod
    def default_questions():
        return [
            {
                "id": "1",
                "text": "Какой тип данных используется для целых чисел в Python?",
                "options": ["int", "float", "str", "bool"],
                "correct": 1,
                "points": 1,
            },
            {
                "id": "2",
                "text": "Какая библиотека используется для создания графического интерфейса?",
                "options": ["Tkinter", "NumPy", "Pandas", "Requests"],
                "correct": 1,
                "points": 1,
            },
            {
                "id": "3",
                "text": "Какой метод добавляет элемент в конец списка?",
                "options": ["add()", "append()", "insert()", "push()"],
                "correct": 2,
                "points": 1,
            },
            {
                "id": "4",
                "text": "Как обозначается цикл в Python?",
                "options": ["repeat", "loop", "for", "iterate"],
                "correct": 3,
                "points": 1,
            },
            {
                "id": "5",
                "text": "Какой оператор используется для проверки равенства?",
                "options": ["=", "==", "!=", "<="],
                "correct": 2,
                "points": 1,
            },
        ]


class TestingApp(tk.Tk):
    def __init__(self):
        super().__init__()
        self.title("Система тестирования студентов")
        self.geometry("900x650")
        self.minsize(900, 650)
        self.store = DataStore()
        self.questions = []
        self.results = []
        self.role = None
        self.answers = {}
        self.current_index = 0
        self.remaining_seconds = TEST_DURATION_SECONDS
        self.timer_job = None
        self.test_active = False
        self.student_info = {}

        self._configure_styles()
        self._build_layout()
        self._load_data()

    def _configure_styles(self):
        style = ttk.Style(self)
        style.configure("Title.TLabel", font=("Arial", 18, "bold"))
        style.configure("Section.TLabelframe.Label", font=("Arial", 11, "bold"))
        style.configure("Primary.TButton", padding=(10, 6))

    def _build_layout(self):
        header = ttk.Frame(self, padding=12)
        header.pack(fill="x")
        ttk.Label(
            header,
            text="Система тестирования студентов",
            style="Title.TLabel",
        ).pack(side="left")

        self.content = ttk.Frame(self, padding=12)
        self.content.pack(fill="both", expand=True)
        self._show_login()

    def _clear_content(self):
        for widget in self.content.winfo_children():
            widget.destroy()

    def _load_data(self):
        try:
            self.questions = self.store.load_questions()
            self.results = self.store.load_results()
        except RuntimeError as error:
            messagebox.showerror("Ошибка загрузки", str(error))

    def _show_login(self):
        self._stop_timer()
        self._clear_content()
        frame = ttk.LabelFrame(self.content, text="Вход в систему", padding=24)
        frame.place(relx=0.5, rely=0.5, anchor="center", width=480, height=330)

        ttk.Label(frame, text="Выберите роль:", font=("Arial", 12)).pack(pady=(10, 8))
        self.role_var = tk.StringVar(value="student")
        ttk.Radiobutton(frame, text="Студент", variable=self.role_var, value="student").pack(
            anchor="w", padx=110, pady=4
        )
        ttk.Radiobutton(
            frame, text="Преподаватель", variable=self.role_var, value="teacher"
        ).pack(anchor="w", padx=110, pady=4)

        ttk.Label(frame, text="Пароль преподавателя:").pack(anchor="w", padx=110, pady=(14, 2))
        self.password_var = tk.StringVar()
        ttk.Entry(frame, textvariable=self.password_var, show="*").pack(
            fill="x", padx=110
        )
        ttk.Label(
            frame,
            text="Для студента пароль не требуется.",
            foreground="#555555",
        ).pack(pady=(8, 12))
        ttk.Button(
            frame,
            text="Войти",
            style="Primary.TButton",
            command=self._login,
        ).pack(pady=6)

    def _login(self):
        role = self.role_var.get()
        if role == "teacher" and self.password_var.get() != TEACHER_PASSWORD:
            messagebox.showerror("Ошибка входа", "Неверный пароль преподавателя.")
            return
        self.role = role
        if role == "teacher":
            self._show_teacher_dashboard()
        else:
            self._show_student_registration()

    def _show_student_registration(self):
        self._clear_content()
        frame = ttk.LabelFrame(self.content, text="Регистрация студента", padding=24)
        frame.place(relx=0.5, rely=0.5, anchor="center", width=560, height=470)

        fields = [
            ("Ф.И.О.", "full_name"),
            ("Группа", "group"),
            ("Дисциплина", "discipline"),
            ("Дата тестирования", "test_date"),
        ]
        self.registration_vars = {}
        for label_text, key in fields:
            ttk.Label(frame, text=label_text).pack(anchor="w", pady=(10, 2))
            var = tk.StringVar(value=date.today().isoformat() if key == "test_date" else "")
            self.registration_vars[key] = var
            ttk.Entry(frame, textvariable=var).pack(fill="x")

        ttk.Label(
            frame,
            text=f"Время на тест: {TEST_DURATION_SECONDS // 60} минут",
            foreground="#555555",
        ).pack(pady=(14, 8))
        ttk.Button(
            frame,
            text="Начать тест",
            style="Primary.TButton",
            command=self._start_test,
        ).pack(pady=6)
        ttk.Button(frame, text="Выйти", command=self._show_login).pack(pady=4)

    def _start_test(self):
        info = {key: var.get().strip() for key, var in self.registration_vars.items()}
        missing = [label for key, label in [
            ("full_name", "Ф.И.О."),
            ("group", "группа"),
            ("discipline", "дисциплина"),
            ("test_date", "дата"),
        ] if not info[key]]
        if missing:
            messagebox.showwarning(
                "Не заполнены поля",
                "Заполните обязательные поля: " + ", ".join(missing) + ".",
            )
            return
        try:
            date.fromisoformat(info["test_date"])
        except ValueError:
            messagebox.showwarning("Неверная дата", "Введите дату в формате ГГГГ-ММ-ДД.")
            return
        if not self.questions:
            messagebox.showwarning("Нет вопросов", "Банк вопросов пуст.")
            return

        self.student_info = info
        self.answers = {}
        self.current_index = 0
        self.remaining_seconds = TEST_DURATION_SECONDS
        self.test_active = True
        self._show_test_screen()
        self._tick_timer()

    def _show_test_screen(self):
        self._clear_content()
        top = ttk.Frame(self.content)
        top.pack(fill="x", pady=(0, 8))
        self.question_counter_var = tk.StringVar()
        ttk.Label(top, textvariable=self.question_counter_var).pack(side="left")
        self.timer_var = tk.StringVar()
        ttk.Label(top, textvariable=self.timer_var, font=("Arial", 12, "bold")).pack(
            side="right"
        )

        self.progress = ttk.Progressbar(self.content, maximum=len(self.questions))
        self.progress.pack(fill="x", pady=(0, 12))

        question_frame = ttk.LabelFrame(self.content, text="Вопрос", padding=20)
        question_frame.pack(fill="both", expand=True)
        self.question_text_var = tk.StringVar()
        ttk.Label(
            question_frame,
            textvariable=self.question_text_var,
            wraplength=780,
            font=("Arial", 13),
        ).pack(anchor="w", pady=(4, 18))

        self.answer_var = tk.IntVar(value=0)
        self.option_widgets = []
        for number in range(1, 5):
            radio = ttk.Radiobutton(
                question_frame,
                text="",
                variable=self.answer_var,
                value=number,
            )
            radio.pack(anchor="w", pady=7)
            self.option_widgets.append(radio)

        navigation = ttk.Frame(self.content)
        navigation.pack(fill="x", pady=(12, 0))
        ttk.Button(
            navigation,
            text="Предыдущий вопрос",
            command=self._previous_question,
        ).pack(side="left")
        ttk.Button(
            navigation,
            text="Следующий вопрос",
            command=self._next_question,
        ).pack(side="left", padx=8)
        ttk.Button(
            navigation,
            text="Завершить тест",
            style="Primary.TButton",
            command=self._finish_test,
        ).pack(side="right")
        self._render_question()

    def _render_question(self):
        question = self.questions[self.current_index]
        self.question_counter_var.set(
            f"Вопрос {self.current_index + 1} из {len(self.questions)} "
            f"({question['points']} балл.)"
        )
        self.question_text_var.set(question["text"])
        for widget, option in zip(self.option_widgets, question["options"]):
            widget.configure(text=option)
        self.answer_var.set(self.answers.get(self.current_index, 0))
        self.progress["value"] = self.current_index + 1
        self._update_timer_label()

    def _save_current_answer(self):
        answer = self.answer_var.get()
        if answer:
            self.answers[self.current_index] = answer
        else:
            self.answers.pop(self.current_index, None)

    def _previous_question(self):
        self._save_current_answer()
        if self.current_index > 0:
            self.current_index -= 1
            self._render_question()

    def _next_question(self):
        self._save_current_answer()
        if self.current_index < len(self.questions) - 1:
            self.current_index += 1
            self._render_question()

    def _tick_timer(self):
        if not self.test_active:
            return
        self._update_timer_label()
        if self.remaining_seconds <= 0:
            self.test_active = False
            messagebox.showwarning("Время истекло", "Тест завершён автоматически.")
            self._complete_test()
            return
        self.remaining_seconds -= 1
        self.timer_job = self.after(1000, self._tick_timer)

    def _update_timer_label(self):
        if hasattr(self, "timer_var"):
            minutes, seconds = divmod(max(self.remaining_seconds, 0), 60)
            self.timer_var.set(f"Осталось: {minutes:02d}:{seconds:02d}")

    def _stop_timer(self):
        if self.timer_job is not None:
            self.after_cancel(self.timer_job)
            self.timer_job = None
        self.test_active = False

    def _finish_test(self):
        self._save_current_answer()
        unanswered = len(self.questions) - len(self.answers)
        if unanswered and not messagebox.askyesno(
            "Завершение теста",
            f"Без ответа осталось вопросов: {unanswered}. Завершить тест?",
        ):
            return
        self._complete_test()

    def _complete_test(self):
        self._stop_timer()
        result = calculate_result(self.questions, self.answers)
        result.update(
            {
                "full_name": self.student_info["full_name"],
                "group": self.student_info["group"],
                "discipline": self.student_info["discipline"],
                "date": self.student_info["test_date"],
            }
        )
        self.results.append(result)
        try:
            self.store.save_results(self.results)
        except RuntimeError as error:
            messagebox.showerror("Ошибка сохранения", str(error))
            return
        self._show_result(result)

    def _show_result(self, result):
        dialog = tk.Toplevel(self)
        dialog.title("Результат тестирования")
        dialog.geometry("560x520")
        dialog.transient(self)
        dialog.grab_set()
        frame = ttk.LabelFrame(dialog, text="Результат тестирования", padding=24)
        frame.pack(fill="both", expand=True, padx=16, pady=16)

        details = [
            ("Ф.И.О.", result["full_name"]),
            ("Группа", result["group"]),
            ("Дисциплина", result["discipline"]),
            ("Правильных ответов", f"{result['correct']} из {len(self.questions)}"),
            ("Неправильных ответов", str(result["incorrect"])),
            ("Баллы", f"{result['points']} из {result['total_points']}"),
            ("Процент", f"{result['percent']:.2f} %"),
            ("Оценка", str(result["grade"])),
        ]
        for label, value in details:
            row = ttk.Frame(frame)
            row.pack(fill="x", pady=5)
            ttk.Label(row, text=label + ":", width=22).pack(side="left")
            ttk.Label(row, text=value, font=("Arial", 11, "bold")).pack(side="left")

        def return_to_registration():
            dialog.destroy()
            self._show_student_registration()

        ttk.Button(
            frame,
            text="Вернуться к регистрации",
            command=return_to_registration,
        ).pack(pady=(24, 6))
        ttk.Button(
            frame,
            text="Выйти",
            command=lambda: (dialog.destroy(), self._show_login()),
        ).pack()

    def _show_teacher_dashboard(self):
        self._clear_content()
        notebook = ttk.Notebook(self.content)
        notebook.pack(fill="both", expand=True)
        questions_tab = ttk.Frame(notebook, padding=10)
        results_tab = ttk.Frame(notebook, padding=10)
        notebook.add(questions_tab, text="Банк вопросов")
        notebook.add(results_tab, text="Результаты")
        self._build_question_manager(questions_tab)
        self._build_results_view(results_tab)
        ttk.Button(self.content, text="Выйти", command=self._show_login).pack(
            anchor="e", pady=(8, 0)
        )

    def _build_question_manager(self, parent):
        columns = ("number", "text", "correct", "points")
        self.question_tree = ttk.Treeview(
            parent, columns=columns, show="headings", height=16
        )
        headings = {
            "number": "№",
            "text": "Вопрос",
            "correct": "Правильный ответ",
            "points": "Баллы",
        }
        widths = {"number": 50, "text": 530, "correct": 150, "points": 80}
        for column in columns:
            self.question_tree.heading(column, text=headings[column])
            self.question_tree.column(column, width=widths[column], anchor="w")
        scrollbar = ttk.Scrollbar(
            parent, orient="vertical", command=self.question_tree.yview
        )
        self.question_tree.configure(yscrollcommand=scrollbar.set)
        self.question_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")

        buttons = ttk.Frame(parent)
        buttons.pack(fill="x", pady=(8, 0))
        ttk.Button(buttons, text="Добавить", command=self._add_question).pack(
            side="left", padx=3
        )
        ttk.Button(buttons, text="Редактировать", command=self._edit_question).pack(
            side="left", padx=3
        )
        ttk.Button(buttons, text="Удалить", command=self._delete_question).pack(
            side="left", padx=3
        )
        ttk.Button(buttons, text="Обновить", command=self._refresh_question_tree).pack(
            side="right", padx=3
        )
        self._refresh_question_tree()

    def _refresh_question_tree(self):
        for item in self.question_tree.get_children():
            self.question_tree.delete(item)
        for index, question in enumerate(self.questions, start=1):
            self.question_tree.insert(
                "",
                "end",
                iid=str(index - 1),
                values=(index, question["text"], question["correct"], question["points"]),
            )

    def _selected_question_index(self):
        selected = self.question_tree.selection()
        if not selected:
            messagebox.showwarning("Вопрос не выбран", "Выберите вопрос в таблице.")
            return None
        return int(selected[0])

    def _add_question(self):
        self._open_question_editor()

    def _edit_question(self):
        index = self._selected_question_index()
        if index is not None:
            self._open_question_editor(index)

    def _delete_question(self):
        index = self._selected_question_index()
        if index is None:
            return
        if messagebox.askyesno(
            "Удаление вопроса",
            "Удалить выбранный вопрос? Это действие нельзя отменить.",
        ):
            del self.questions[index]
            self._save_questions_from_editor()

    def _save_questions_from_editor(self):
        try:
            self.store.save_questions(self.questions)
        except RuntimeError as error:
            messagebox.showerror("Ошибка сохранения", str(error))
            return
        self._refresh_question_tree()

    def _open_question_editor(self, index=None):
        question = self.questions[index] if index is not None else None
        dialog = tk.Toplevel(self)
        dialog.title("Редактирование вопроса" if question else "Новый вопрос")
        dialog.geometry("620x520")
        dialog.transient(self)
        dialog.grab_set()

        fields = [
            ("Текст вопроса", "text"),
            ("Вариант 1", "option1"),
            ("Вариант 2", "option2"),
            ("Вариант 3", "option3"),
            ("Вариант 4", "option4"),
        ]
        variables = {}
        for label_text, key in fields:
            ttk.Label(dialog, text=label_text).pack(anchor="w", padx=20, pady=(8, 2))
            var = tk.StringVar()
            variables[key] = var
            ttk.Entry(dialog, textvariable=var).pack(fill="x", padx=20)

        ttk.Label(dialog, text="Правильный ответ (1–4)").pack(
            anchor="w", padx=20, pady=(10, 2)
        )
        correct_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=correct_var).pack(fill="x", padx=20)
        ttk.Label(dialog, text="Количество баллов").pack(
            anchor="w", padx=20, pady=(10, 2)
        )
        points_var = tk.StringVar()
        ttk.Entry(dialog, textvariable=points_var).pack(fill="x", padx=20)

        if question:
            variables["text"].set(question["text"])
            for number, option in enumerate(question["options"], start=1):
                variables[f"option{number}"].set(option)
            correct_var.set(str(question["correct"]))
            points_var.set(str(question["points"]))

        def save():
            values = {key: var.get().strip() for key, var in variables.items()}
            if any(not value for value in values.values()):
                messagebox.showwarning(
                    "Пустые поля", "Заполните текст и все четыре варианта ответа."
                )
                return
            try:
                correct = int(correct_var.get())
                points = int(points_var.get())
                if correct not in range(1, 5):
                    raise ValueError("Номер ответа должен быть от 1 до 4.")
                if points <= 0:
                    raise ValueError("Количество баллов должно быть положительным.")
            except ValueError as error:
                messagebox.showwarning("Неверные данные", str(error))
                return

            new_question = {
                "id": str(max([int(item["id"]) for item in self.questions] or [0]) + 1)
                if question is None
                else question["id"],
                "text": values["text"],
                "options": [values[f"option{i}"] for i in range(1, 5)],
                "correct": correct,
                "points": points,
            }
            if question is None:
                self.questions.append(new_question)
            else:
                self.questions[index] = new_question
            self._save_questions_from_editor()
            dialog.destroy()

        ttk.Button(dialog, text="Сохранить", command=save).pack(pady=20)

    def _build_results_view(self, parent):
        filters = ttk.Frame(parent)
        filters.pack(fill="x", pady=(0, 8))
        ttk.Label(filters, text="Поиск:").pack(side="left")
        self.search_var = tk.StringVar()
        ttk.Entry(filters, textvariable=self.search_var, width=22).pack(
            side="left", padx=(4, 12)
        )
        ttk.Label(filters, text="Дисциплина:").pack(side="left")
        self.discipline_filter_var = tk.StringVar()
        self.discipline_filter = ttk.Combobox(
            filters, textvariable=self.discipline_filter_var, width=18
        )
        self.discipline_filter.pack(side="left", padx=(4, 12))
        ttk.Label(filters, text="Оценка:").pack(side="left")
        self.grade_filter_var = tk.StringVar()
        ttk.Combobox(
            filters,
            textvariable=self.grade_filter_var,
            values=["", "5", "4", "3", "2"],
            width=6,
            state="readonly",
        ).pack(side="left", padx=(4, 12))
        ttk.Button(filters, text="Найти", command=self._refresh_results_tree).pack(
            side="left", padx=3
        )
        ttk.Button(filters, text="Сбросить", command=self._reset_filters).pack(
            side="left", padx=3
        )

        sort_frame = ttk.Frame(parent)
        sort_frame.pack(fill="x", pady=(0, 8))
        ttk.Label(sort_frame, text="Сортировка:").pack(side="left")
        self.sort_var = tk.StringVar(value="percent")
        ttk.Radiobutton(
            sort_frame,
            text="По проценту",
            variable=self.sort_var,
            value="percent",
            command=self._refresh_results_tree,
        ).pack(side="left", padx=5)
        ttk.Radiobutton(
            sort_frame,
            text="По дате",
            variable=self.sort_var,
            value="date",
            command=self._refresh_results_tree,
        ).pack(side="left", padx=5)

        columns = (
            "full_name",
            "group",
            "discipline",
            "correct",
            "percent",
            "grade",
            "date",
        )
        self.results_tree = ttk.Treeview(
            parent, columns=columns, show="headings", height=18
        )
        headings = {
            "full_name": "Ф.И.О.",
            "group": "Группа",
            "discipline": "Дисциплина",
            "correct": "Правильные",
            "percent": "Процент",
            "grade": "Оценка",
            "date": "Дата",
        }
        widths = {
            "full_name": 180,
            "group": 100,
            "discipline": 150,
            "correct": 90,
            "percent": 90,
            "grade": 75,
            "date": 100,
        }
        for column in columns:
            self.results_tree.heading(column, text=headings[column])
            self.results_tree.column(column, width=widths[column], anchor="w")
        scrollbar = ttk.Scrollbar(
            parent, orient="vertical", command=self.results_tree.yview
        )
        self.results_tree.configure(yscrollcommand=scrollbar.set)
        self.results_tree.pack(side="left", fill="both", expand=True)
        scrollbar.pack(side="right", fill="y")
        self._refresh_results_tree()

    def _refresh_results_tree(self):
        disciplines = sorted({item["discipline"] for item in self.results})
        self.discipline_filter["values"] = [""] + disciplines
        filtered = filter_results(
            self.results,
            self.search_var.get(),
            self.discipline_filter_var.get(),
            self.grade_filter_var.get(),
        )
        filtered.sort(
            key=lambda item: item[self.sort_var.get()],
            reverse=True,
        )
        for item in self.results_tree.get_children():
            self.results_tree.delete(item)
        for result in filtered:
            self.results_tree.insert(
                "",
                "end",
                values=(
                    result["full_name"],
                    result["group"],
                    result["discipline"],
                    result["correct"],
                    f"{result['percent']:.2f}",
                    result["grade"],
                    result["date"],
                ),
            )

    def _reset_filters(self):
        self.search_var.set("")
        self.discipline_filter_var.set("")
        self.grade_filter_var.set("")
        self._refresh_results_tree()


if __name__ == "__main__":
    app = TestingApp()
    app.mainloop()
