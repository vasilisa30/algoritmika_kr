-- Статусы отправки/просмотра для домашек (решение ученика и комментарий учителя)

-- Решение ученика: когда сохранено и когда просмотрено преподавателем
IF COL_LENGTH('dbo.assignment_result_student', 'saved_at') IS NULL
BEGIN
    ALTER TABLE dbo.assignment_result_student
    ADD saved_at DATETIME2 NULL;
END
GO

IF COL_LENGTH('dbo.assignment_result_student', 'viewed_by_teacher_at') IS NULL
BEGIN
    ALTER TABLE dbo.assignment_result_student
    ADD viewed_by_teacher_at DATETIME2 NULL;
END
GO

-- Комментарий преподавателя: когда обновлён и когда просмотрен учеником
IF COL_LENGTH('dbo.assignment_result', 'comment_updated_at') IS NULL
BEGIN
    ALTER TABLE dbo.assignment_result
    ADD comment_updated_at DATETIME2 NULL;
END
GO

IF COL_LENGTH('dbo.assignment_result', 'comment_viewed_by_student_at') IS NULL
BEGIN
    ALTER TABLE dbo.assignment_result
    ADD comment_viewed_by_student_at DATETIME2 NULL;
END
GO

