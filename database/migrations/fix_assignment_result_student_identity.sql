-- Таблица создана вручную без IDENTITY: INSERT падает с ошибкой NULL в id_assignment_result_student.
-- Скрипт пересоздаёт таблицу с автоинкрементом (данные копируются, если уже есть).

IF OBJECT_ID(N'dbo.assignment_result_student', N'U') IS NULL
BEGIN
    RAISERROR(N'Таблица assignment_result_student не найдена. Сначала выполните add_assignment_result_student.sql', 16, 1);
    RETURN;
END
GO

IF NOT EXISTS (
    SELECT 1
    FROM sys.columns
    WHERE object_id = OBJECT_ID(N'dbo.assignment_result_student')
      AND name = N'id_assignment_result_student'
      AND is_identity = 0
)
BEGIN
    PRINT N'id_assignment_result_student уже с IDENTITY — миграция не требуется.';
    RETURN;
END
GO

BEGIN TRANSACTION;

IF OBJECT_ID(N'dbo.assignment_result_student_new', N'U') IS NOT NULL
    DROP TABLE dbo.assignment_result_student_new;
GO

CREATE TABLE dbo.assignment_result_student_new (
    id_assignment_result_student INT IDENTITY(1,1) NOT NULL,
    text NVARCHAR(MAX) NULL,
    files VARCHAR(500) NULL,
    id_student INT NOT NULL,
    id_assignment INT NOT NULL,
    CONSTRAINT PK_assignment_result_student_new PRIMARY KEY (id_assignment_result_student),
    CONSTRAINT uq_assignment_result_student_new UNIQUE (id_student, id_assignment),
    CONSTRAINT fk_assignment_result_student_new_student
        FOREIGN KEY (id_student) REFERENCES dbo.student (id_student),
    CONSTRAINT fk_assignment_result_student_new_assignment
        FOREIGN KEY (id_assignment) REFERENCES dbo.assignment (id_assignment)
);
GO

SET IDENTITY_INSERT dbo.assignment_result_student_new ON;

INSERT INTO dbo.assignment_result_student_new (id_assignment_result_student, text, files, id_student, id_assignment)
SELECT id_assignment_result_student, text, files, id_student, id_assignment
FROM dbo.assignment_result_student;

SET IDENTITY_INSERT dbo.assignment_result_student_new OFF;
GO

DECLARE @max_id INT;
SELECT @max_id = ISNULL(MAX(id_assignment_result_student), 0) FROM dbo.assignment_result_student_new;
DBCC CHECKIDENT (N'dbo.assignment_result_student_new', RESEED, @max_id);
GO

DROP TABLE dbo.assignment_result_student;
GO

EXEC sp_rename N'dbo.assignment_result_student_new', N'assignment_result_student';
EXEC sp_rename N'dbo.PK_assignment_result_student_new', N'PK_assignment_result_student', N'OBJECT';
EXEC sp_rename N'dbo.uq_assignment_result_student_new', N'uq_assignment_result_student', N'OBJECT';
EXEC sp_rename N'dbo.fk_assignment_result_student_new_student', N'fk_assignment_result_student_student', N'OBJECT';
EXEC sp_rename N'dbo.fk_assignment_result_student_new_assignment', N'fk_assignment_result_student_assignment', N'OBJECT';
GO

CREATE NONCLUSTERED INDEX idx_assignment_result_student_assignment
    ON dbo.assignment_result_student (id_assignment);
GO

COMMIT TRANSACTION;
GO

PRINT N'Таблица assignment_result_student исправлена: id_assignment_result_student теперь IDENTITY.';
GO
