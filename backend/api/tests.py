from unittest.mock import patch

from django.test import SimpleTestCase
from rest_framework.test import APIClient

from api.password_utils import (
    apply_password_to_record,
    is_password_hashed,
    pack_password,
    password_for_admin,
    verify_stored_password,
)


class PasswordUtilsTests(SimpleTestCase):
    def test_pack_verify_and_admin_display(self):
        plain = "mySecret123"
        packed = pack_password(plain)
        self.assertTrue(is_password_hashed(packed))
        self.assertIn("\x1e", packed)
        self.assertTrue(verify_stored_password(plain, packed))
        self.assertFalse(verify_stored_password("wrong", packed))
        self.assertEqual(password_for_admin(packed), plain)

    def test_legacy_plaintext(self):
        self.assertTrue(verify_stored_password("legacy", "legacy"))
        self.assertEqual(password_for_admin("legacy"), "legacy")

    def test_apply_password_to_record(self):
        data = {"password": "newpass"}
        apply_password_to_record(data)
        self.assertEqual(password_for_admin(data["password"]), "newpass")
        self.assertTrue(verify_stored_password("newpass", data["password"]))


class LoginApiTests(SimpleTestCase):
    @patch("api.views.queries.create_audit_log")
    @patch("api.views.queries.create_user_session")
    @patch("api.views.queries.get_student_by_credentials")
    def test_login_student_success(self, mock_credentials, mock_create_session, _mock_audit):
        mock_create_session.return_value = "tok-student"
        mock_credentials.return_value = {
            "id_student": 1,
            "username": "stud000001",
            "first_name": "Иван",
            "last_name": "Иванов",
            "middle_name": None,
        }

        client = APIClient()
        response = client.post(
            "/api/auth/login/",
            {"username": "stud000001", "password": "SecretPasswrd12", "role": "student"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["token"], "tok-student")
        self.assertEqual(response.json()["role"], "student")
        self.assertEqual(response.json()["student"]["full_name"], "Иванов Иван")

    @patch("api.views.queries.create_audit_log")
    @patch("api.views.queries.create_user_session")
    @patch("api.views.queries.get_teacher_by_credentials")
    def test_login_teacher_success(self, mock_credentials, mock_create_session, _mock_audit):
        mock_create_session.return_value = "tok-teacher"
        mock_credentials.return_value = {
            "id_service_number": 5,
            "username": "teach00001",
            "first_name": "Мария",
            "last_name": "Петрова",
            "middle_name": "Сергеевна",
        }

        client = APIClient()
        response = client.post(
            "/api/auth/login/",
            {"username": "teach00001", "password": "SecretPasswrd12", "role": "teacher"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["token"], "tok-teacher")
        self.assertEqual(response.json()["role"], "teacher")
        self.assertEqual(response.json()["user"]["full_name"], "Петрова Мария Сергеевна")

    @patch("api.views.queries.create_audit_log")
    @patch("api.views.queries.get_student_by_credentials")
    def test_login_invalid(self, mock_credentials, _mock_audit):
        mock_credentials.return_value = None

        client = APIClient()
        response = client.post(
            "/api/auth/login/",
            {"username": "badusr0001", "password": "Badpass12345678", "role": "student"},
            format="json",
        )

        self.assertEqual(response.status_code, 401)

    @patch("api.views.queries.create_audit_log")
    @patch("api.views.queries.create_user_session")
    @patch("api.views.queries.get_admin_by_credentials")
    def test_login_admin_success(self, mock_credentials, mock_create_session, _mock_audit):
        mock_create_session.return_value = "tok-admin"
        mock_credentials.return_value = {
            "id_service_number": 10,
            "username": "admin00001",
            "first_name": "Анна",
            "last_name": "Смирнова",
            "middle_name": None,
            "position_title": "Администратор школы",
        }

        client = APIClient()
        response = client.post(
            "/api/auth/login/",
            {"username": "admin00001", "password": "SecretPasswrd12", "role": "admin"},
            format="json",
        )

        self.assertEqual(response.status_code, 200)
        self.assertEqual(response.json()["token"], "tok-admin")
        self.assertEqual(response.json()["role"], "admin")
