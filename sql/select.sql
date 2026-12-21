-- 1. Журнал оценок (INNER JOIN)
SELECT grades.id, students.name AS student, subjects.name AS subject, grades.grade
FROM grades
INNER JOIN students ON students.id = grades.student_id
INNER JOIN subjects ON subjects.id = grades.subject_id
ORDER BY grades.id;

-- 2. Средний балл каждого студента (LEFT JOIN)
SELECT students.id, students.name, ROUND(AVG(grades.grade), 2) AS average
FROM students LEFT JOIN grades ON students.id = grades.student_id
GROUP BY students.id, students.name
ORDER BY students.id;

-- 3. Количество оценок по предметам (RIGHT JOIN)
SELECT subjects.id, subjects.name, COUNT(grades.id) AS total
FROM grades RIGHT JOIN subjects ON grades.subject_id = subjects.id
GROUP BY subjects.id, subjects.name
ORDER BY subjects.id;

-- 4. Студенты без оценок (LEFT JOIN)
SELECT students.id, students.name
FROM students LEFT JOIN grades ON students.id = grades.student_id
WHERE grades.id IS NULL
ORDER BY students.id;

-- 5. Минимальная и максимальная оценка по студентам (FULL OUTER JOIN)
SELECT students.id, students.name, MIN(grades.grade) AS lowest, MAX(grades.grade) AS highest
FROM students FULL OUTER JOIN grades ON students.id = grades.student_id
GROUP BY students.id, students.name
ORDER BY students.id;

-- 6. Все сочетания студентов и предметов (CROSS JOIN)
SELECT students.name AS student, subjects.name AS subject
FROM students CROSS JOIN subjects
ORDER BY students.id, subjects.id;

-- 7. Пары одногруппников (SELF JOIN)
SELECT first_student.group_name, first_student.name AS student, second_student.name AS classmate
FROM students AS first_student
JOIN students AS second_student ON first_student.group_name = second_student.group_name
WHERE first_student.id < second_student.id
ORDER BY first_student.id, second_student.id;

-- 8. Студенты со средним баллом выше 4 (GROUP BY и HAVING)
SELECT students.id, students.name, ROUND(AVG(grades.grade), 2) AS average
FROM students INNER JOIN grades ON students.id = grades.student_id
GROUP BY students.id, students.name
HAVING AVG(grades.grade) > 4
ORDER BY students.id;

-- 9. Сумма оценок по предметам (NATURAL JOIN по subject_id)
SELECT subject_id, name, SUM(grade) AS total
FROM subjects AS subjects_by_id(subject_id, name) NATURAL JOIN grades
GROUP BY subject_id, name
ORDER BY subject_id;

-- 10. Сумма оценок каждого студента (SUM)
SELECT students.id, students.name, COALESCE(SUM(grades.grade), 0) AS total
FROM students LEFT JOIN grades ON students.id = grades.student_id
GROUP BY students.id, students.name
ORDER BY students.id;
