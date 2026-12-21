from pathlib import Path

import psycopg


# Локальная база журнала. Пароль хранится отдельно от кода.
def connect():
    return psycopg.connect(
        host="127.0.0.1",
        port=55434,
        dbname="journal",
        user="journal",
        passfile=str(Path(__file__).with_name(".pgpass")),
        autocommit=True,
    )


# SQL-запросы для раздела «Статистика».
REPORTS = [
    ("Журнал оценок (INNER JOIN)", """
        SELECT grades.id, students.name AS student, subjects.name AS subject, grades.grade
        FROM grades
        INNER JOIN students ON students.id = grades.student_id
        INNER JOIN subjects ON subjects.id = grades.subject_id
        ORDER BY grades.id
    """),
    ("Средний балл каждого студента (LEFT JOIN)", """
        SELECT students.id, students.name, ROUND(AVG(grades.grade), 2) AS average
        FROM students LEFT JOIN grades ON students.id = grades.student_id
        GROUP BY students.id, students.name
        ORDER BY students.id
    """),
    ("Количество оценок по предметам (RIGHT JOIN)", """
        SELECT subjects.id, subjects.name, COUNT(grades.id) AS total
        FROM grades RIGHT JOIN subjects ON grades.subject_id = subjects.id
        GROUP BY subjects.id, subjects.name
        ORDER BY subjects.id
    """),
    ("Студенты без оценок (LEFT JOIN)", """
        SELECT students.id, students.name
        FROM students LEFT JOIN grades ON students.id = grades.student_id
        WHERE grades.id IS NULL
        ORDER BY students.id
    """),
    ("Минимальная и максимальная оценка по студентам (FULL OUTER JOIN)", """
        SELECT students.id, students.name, MIN(grades.grade) AS lowest, MAX(grades.grade) AS highest
        FROM students FULL OUTER JOIN grades ON students.id = grades.student_id
        GROUP BY students.id, students.name
        ORDER BY students.id
    """),
    ("Все сочетания студентов и предметов (CROSS JOIN)", """
        SELECT students.name AS student, subjects.name AS subject
        FROM students CROSS JOIN subjects
        ORDER BY students.id, subjects.id
    """),
    ("Пары одногруппников (SELF JOIN)", """
        SELECT first_student.group_name, first_student.name AS student, second_student.name AS classmate
        FROM students AS first_student
        JOIN students AS second_student ON first_student.group_name = second_student.group_name
        WHERE first_student.id < second_student.id
        ORDER BY first_student.id, second_student.id
    """),
    ("Студенты со средним баллом выше 4 (GROUP BY и HAVING)", """
        SELECT students.id, students.name, ROUND(AVG(grades.grade), 2) AS average
        FROM students INNER JOIN grades ON students.id = grades.student_id
        GROUP BY students.id, students.name
        HAVING AVG(grades.grade) > 4
        ORDER BY students.id
    """),
    ("Сумма оценок по предметам (NATURAL JOIN по subject_id)", """
        SELECT subject_id, name, SUM(grade) AS total
        FROM subjects AS subjects_by_id(subject_id, name) NATURAL JOIN grades
        GROUP BY subject_id, name
        ORDER BY subject_id
    """),
    ("Сумма оценок каждого студента (SUM)", """
        SELECT students.id, students.name, COALESCE(SUM(grades.grade), 0) AS total
        FROM students LEFT JOIN grades ON students.id = grades.student_id
        GROUP BY students.id, students.name
        ORDER BY students.id
    """),
]


def show(db, sql):
    result = db.execute(sql)
    print(" | ".join(column.name for column in result.description))
    if result.rowcount == 0:
        print("Нет данных")
    for row in result:
        values = []
        for value in row:
            values.append("—" if value is None else str(value))
        print(" | ".join(values))


def number(prompt):
    value = int(input(prompt))
    if value < 1:
        raise ValueError
    return value


def text(prompt):
    value = input(prompt).strip()
    if not value:
        raise ValueError
    return value


def change(db, sql, params):
    # Значения пользователя передаются отдельно от текста SQL.
    row = db.execute(sql, params).fetchone()
    if row:
        print("Готово. ID записи:", row[0])
    else:
        print("Запись не найдена.")


def students(db, action):
    show(db, "SELECT id, name, group_name FROM students ORDER BY id")
    if action == "2":
        name = text("ФИО: ")
        group = text("Группа: ")
        change(db, "INSERT INTO students (name, group_name) VALUES (%s, %s) RETURNING id",
               (name, group))
    elif action == "3":
        student = number("ID студента: ")
        name = text("Новое ФИО: ")
        group = text("Новая группа: ")
        change(db, "UPDATE students SET name = %s, group_name = %s WHERE id = %s RETURNING id",
               (name, group, student))
    elif action == "4":
        student = number("ID студента: ")
        if input("Удалить студента и все его оценки? Введите да: ").strip().lower() == "да":
            change(db, "DELETE FROM students WHERE id = %s RETURNING id", (student,))


def subjects(db, action):
    show(db, "SELECT id, name FROM subjects ORDER BY id")
    if action == "2":
        name = text("Название: ")
        change(db, "INSERT INTO subjects (name) VALUES (%s) RETURNING id", (name,))
    elif action == "3":
        subject = number("ID предмета: ")
        name = text("Новое название: ")
        change(db, "UPDATE subjects SET name = %s WHERE id = %s RETURNING id", (name, subject))
    elif action == "4":
        subject = number("ID предмета: ")
        if input("Удалить предмет и все его оценки? Введите да: ").strip().lower() == "да":
            change(db, "DELETE FROM subjects WHERE id = %s RETURNING id", (subject,))


def grades(db, action):
    if action == "2":
        show(db, "SELECT id, name, group_name FROM students ORDER BY id")
        student = number("ID студента: ")
        show(db, "SELECT id, name FROM subjects ORDER BY id")
        subject = number("ID предмета: ")
        grade = number("Оценка от 2 до 5: ")
        change(db, "INSERT INTO grades (student_id, subject_id, grade) VALUES (%s, %s, %s) RETURNING id",
               (student, subject, grade))
    else:
        show(db, REPORTS[0][1])
        if action == "3":
            record = number("ID записи с оценкой: ")
            grade = number("Новая оценка от 2 до 5: ")
            change(db, "UPDATE grades SET grade = %s WHERE id = %s RETURNING id", (grade, record))
        elif action == "4":
            record = number("ID записи с оценкой: ")
            if input("Удалить оценку? Введите да: ").strip().lower() == "да":
                change(db, "DELETE FROM grades WHERE id = %s RETURNING id", (record,))


def statistics(db):
    while True:
        print("\nСТАТИСТИКА")
        for index, (title, sql) in enumerate(REPORTS, 1):
            print(index, title)
        print("0 Назад")
        choice = int(input("Номер отчёта: "))
        if choice == 0:
            return
        if 1 <= choice <= len(REPORTS):
            show(db, REPORTS[choice - 1][1])
        else:
            print("Нет такого отчёта.")


def menu(db):
    sections = {"1": "Студенты", "2": "Предметы", "3": "Оценки"}
    while True:
        print("\nЭЛЕКТРОННЫЙ ЖУРНАЛ")
        print("1. Студенты\n2. Предметы\n3. Оценки\n4. Статистика\n0. Выход")
        choice = input("Раздел: ").strip()
        if choice == "0":
            return
        if choice not in ("1", "2", "3", "4"):
            print("Нет такого раздела.")
            continue

        while True:
            try:
                if choice == "4":
                    statistics(db)
                    break
                print("\n" + sections[choice])
                print("1. Показать\n2. Добавить\n3. Изменить\n4. Удалить\n0. Назад")
                action = input("Действие: ").strip()
                if action == "0":
                    break
                if action not in ("1", "2", "3", "4"):
                    print("Нет такого действия.")
                elif choice == "1":
                    students(db, action)
                elif choice == "2":
                    subjects(db, action)
                else:
                    grades(db, action)
            except ValueError:
                print("Проверьте ввод. Текст не должен быть пустым, номер должен быть целым.")
            except psycopg.errors.ForeignKeyViolation:
                print("Студент или предмет не найден.")
            except psycopg.errors.UniqueViolation:
                print("Такой предмет уже есть.")
            except psycopg.errors.CheckViolation:
                print("Допустимы оценки от 2 до 5.")
            except psycopg.errors.NumericValueOutOfRange:
                print("Слишком большое число.")


if __name__ == "__main__":
    # Каждое изменение сохраняется сразу.
    try:
        with connect() as db:
            menu(db)
    except (EOFError, KeyboardInterrupt):
        print("\nВыход из журнала.")
