-- Замените NULL на номера своих записей. Удаление студента или предмета удаляет его оценки.
DELETE FROM grades WHERE id = NULL RETURNING *;
DELETE FROM subjects WHERE id = NULL RETURNING *;
DELETE FROM students WHERE id = NULL RETURNING *;
