from django.core.management.base import BaseCommand
from django.db import connection

from api.password_utils import _PACK_SEP, is_password_hashed, pack_password, password_for_admin


class Command(BaseCommand):
    help = (
        "Упаковать пароли в одну колонку password (хеш+подпись), "
        "удалить password_hash при наличии"
    )

    def handle(self, *args, **options):
        self._ensure_password_width()
        student_count = self._consolidate_table("student", "id_student")
        employee_count = self._consolidate_table("employee", "id_service_number")
        self._drop_password_hash_columns()
        self.stdout.write(
            self.style.SUCCESS(
                f"Готово: student={student_count}, employee={employee_count} записей упаковано"
            )
        )

    def _ensure_password_width(self) -> None:
        for table in ("student", "employee"):
            with connection.cursor() as cursor:
                cursor.execute(
                    "SELECT COL_LENGTH(%s, 'password')",
                    [f"dbo.{table}"],
                )
                length = cursor.fetchone()[0]
                if length is not None and length < 512:
                    cursor.execute(
                        f"ALTER TABLE dbo.{table} ALTER COLUMN password VARCHAR(512) NULL"
                    )
                    self.stdout.write(f"Расширена колонка password в {table} до VARCHAR(512)")

    def _has_password_hash_column(self, table: str) -> bool:
        with connection.cursor() as cursor:
            cursor.execute(
                "SELECT COL_LENGTH(%s, 'password_hash')",
                [f"dbo.{table}"],
            )
            return cursor.fetchone()[0] is not None

    def _consolidate_table(self, table: str, id_column: str) -> int:
        has_hash_col = self._has_password_hash_column(table)
        if has_hash_col:
            sql = f"""
                SELECT {id_column}, password, password_hash
                FROM {table}
                WHERE password IS NOT NULL AND LTRIM(RTRIM(password)) <> ''
            """
        else:
            sql = f"""
                SELECT {id_column}, password
                FROM {table}
                WHERE password IS NOT NULL AND LTRIM(RTRIM(password)) <> ''
            """
        updated = 0
        with connection.cursor() as cursor:
            cursor.execute(sql)
            rows = cursor.fetchall()

        for row in rows:
            row_id = row[0]
            stored_password = row[1]
            stored_hash = row[2] if has_hash_col and len(row) > 2 else None

            if _PACK_SEP in (stored_password or ""):
                continue

            plain = None
            if stored_password and not is_password_hashed(stored_password):
                plain = stored_password
            elif stored_hash and not is_password_hashed(stored_hash):
                plain = stored_hash

            if plain:
                packed = pack_password(plain)
            elif stored_hash and is_password_hashed(stored_hash):
                packed = stored_hash
            elif stored_password and is_password_hashed(stored_password):
                packed = stored_password
            else:
                continue

            with connection.cursor() as cursor:
                cursor.execute(
                    f"UPDATE {table} SET password = %s WHERE {id_column} = %s",
                    [packed, row_id],
                )
                updated += cursor.rowcount

            if plain and password_for_admin(packed) != plain:
                self.stdout.write(
                    self.style.WARNING(
                        f"{table} id={row_id}: проверка расшифровки не совпала"
                    )
                )
        return updated

    def _drop_password_hash_columns(self) -> None:
        for table in ("student", "employee"):
            if not self._has_password_hash_column(table):
                continue
            with connection.cursor() as cursor:
                cursor.execute(f"ALTER TABLE dbo.{table} DROP COLUMN password_hash")
            self.stdout.write(f"Удалена колонка password_hash из {table}")
