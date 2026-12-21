-- В Query Tool замените NULL в каждой команде на id соответствующей строки из insert.sql.
UPDATE students SET group_name = 'ИС-24' WHERE id = NULL RETURNING *;
UPDATE subjects SET name = 'Экономика' WHERE id = NULL RETURNING *;
UPDATE grades SET grade = 5 WHERE id = NULL RETURNING *;
