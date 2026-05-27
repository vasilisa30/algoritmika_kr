-- Добавление поля files в таблицу lesson (если ещё не добавлено в БД)
IF COL_LENGTH('dbo.lesson', 'files') IS NULL
BEGIN
    ALTER TABLE dbo.lesson
    ADD files VARCHAR(500) NULL;
END
GO
