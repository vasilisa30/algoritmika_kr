-- Один столбец password: расширить под упакованный хеш+подпись, убрать password_hash
IF COL_LENGTH('dbo.student', 'password') IS NOT NULL
   AND COL_LENGTH('dbo.student', 'password') < 512
BEGIN
    ALTER TABLE dbo.student ALTER COLUMN password VARCHAR(512) NULL;
END
GO

IF COL_LENGTH('dbo.employee', 'password') IS NOT NULL
   AND COL_LENGTH('dbo.employee', 'password') < 512
BEGIN
    ALTER TABLE dbo.employee ALTER COLUMN password VARCHAR(512) NULL;
END
GO

IF COL_LENGTH('dbo.student', 'password_hash') IS NOT NULL
BEGIN
    ALTER TABLE dbo.student DROP COLUMN password_hash;
END
GO

IF COL_LENGTH('dbo.employee', 'password_hash') IS NOT NULL
BEGIN
    ALTER TABLE dbo.employee DROP COLUMN password_hash;
END
GO
