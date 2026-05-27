-- Решения учеников (отдельно от оценки и комментария преподавателя в assignment_result)
IF OBJECT_ID(N'dbo.assignment_result_student', N'U') IS NULL
BEGIN
    CREATE TABLE dbo.assignment_result_student (
        id_assignment_result_student INT IDENTITY(1,1) NOT NULL,
        text NVARCHAR(MAX) NULL,
        files VARCHAR(500) NULL,
        id_student INT NOT NULL,
        id_assignment INT NOT NULL,
        CONSTRAINT PK_assignment_result_student PRIMARY KEY (id_assignment_result_student),
        CONSTRAINT uq_assignment_result_student UNIQUE (id_student, id_assignment),
        CONSTRAINT fk_assignment_result_student_student
            FOREIGN KEY (id_student) REFERENCES dbo.student (id_student),
        CONSTRAINT fk_assignment_result_student_assignment
            FOREIGN KEY (id_assignment) REFERENCES dbo.assignment (id_assignment)
    );

    CREATE NONCLUSTERED INDEX idx_assignment_result_student_assignment
        ON dbo.assignment_result_student (id_assignment);
END
GO
