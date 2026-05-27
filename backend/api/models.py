from django.db import models


class Student(models.Model):
    id_student = models.AutoField(primary_key=True, db_column="id_student")
    username = models.CharField(max_length=10, db_column="username")
    password = models.CharField(max_length=255, db_column="password")
    first_name = models.CharField(max_length=50, db_column="first_name")
    last_name = models.CharField(max_length=50, db_column="last_name")
    middle_name = models.CharField(max_length=50, null=True, blank=True, db_column="middle_name")
    birth_date = models.DateField(db_column="birth_date")
    gender = models.CharField(max_length=1, null=True, blank=True, db_column="gender")
    admission_date = models.DateField(db_column="admission_date")
    phone = models.CharField(max_length=20, null=True, blank=True, db_column="phone")

    class Meta:
        managed = False
        db_table = "student"

    @property
    def full_name(self):
        parts = [self.last_name, self.first_name]
        if self.middle_name:
            parts.append(self.middle_name)
        return " ".join(parts)


class Course(models.Model):
    id_course = models.AutoField(primary_key=True, db_column="id_course")
    title = models.CharField(max_length=100, db_column="title")
    description = models.CharField(max_length=1000, null=True, blank=True, db_column="description")

    class Meta:
        managed = False
        db_table = "course"
