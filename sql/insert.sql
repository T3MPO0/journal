-- Пример для исходной базы. Запомните id каждой добавленной строки.
INSERT INTO students (name, group_name) VALUES ('Павел Тестов', 'ИС-23') RETURNING *;
INSERT INTO subjects (name) VALUES ('География') RETURNING *;
-- У студента 1 появится дополнительная оценка по предмету 2.
INSERT INTO grades (student_id, subject_id, grade) VALUES (1, 2, 4) RETURNING *;
