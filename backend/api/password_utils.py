"""
Пароль в одной колонке password: хеш для входа + подписанный фрагмент для показа в админке.
"""

import re

from django.conf import settings
from django.contrib.auth.hashers import check_password, make_password
from django.core.signing import BadSignature, Signer

# Редкий разделитель (не встречается в pbkdf2-хеше)
_PACK_SEP = "\x1e"


def _display_signer() -> Signer:
    return Signer(salt="algoritmika-password-display", key=settings.SECRET_KEY)


def is_password_hashed(value: str | None) -> bool:
    if not value:
        return False
    head = value.split(_PACK_SEP, 1)[0]
    return (
        head.startswith("pbkdf2_")
        or head.startswith("argon2")
        or head.startswith("bcrypt")
    )


def pack_password(plain_password: str) -> str:
    """Сохранить в password: хеш + подпись открытого пароля для админки."""
    hashed = make_password(plain_password)
    token = _display_signer().sign(plain_password)
    return f"{hashed}{_PACK_SEP}{token}"


def password_for_admin(stored: str | None) -> str:
    """Человекочитаемый пароль для API админки."""
    if not stored:
        return ""
    if _PACK_SEP in stored:
        token = stored.split(_PACK_SEP, 1)[1]
        try:
            return _display_signer().unsign(token)
        except BadSignature:
            return ""
    if is_password_hashed(stored):
        return ""
    return stored


def verify_stored_password(plain_password: str, stored: str | None) -> bool:
    if not stored:
        return False
    hash_part = stored.split(_PACK_SEP, 1)[0]
    if is_password_hashed(hash_part):
        return check_password(plain_password, hash_part)
    return hash_part == plain_password


def apply_password_to_record(data: dict) -> None:
    if "password" not in data:
        return
    plain = data.get("password")
    if plain is None or plain == "":
        return
    if _PACK_SEP in plain:
        return
    if is_password_hashed(plain):
        return
    data["password"] = pack_password(plain)


def validate_password(plain: str) -> str | None:
    """
    Простая валидация пароля для админки.
    Возвращает строку с ошибкой или None, если пароль ок.
    """
    if plain is None or plain == "":
        return "Пароль обязателен."
    if len(plain) != 15:
        return "Пароль должен состоять ровно из 15 символов."
    if not re.fullmatch(r"[A-Za-z0-9]+", plain):
        return "Пароль должен состоять только из латинских букв и цифр."
    return None


def validate_username(username: str) -> str | None:
    if username is None or username == "":
        return "Логин обязателен."
    if len(username) != 10:
        return "Логин должен состоять ровно из 10 символов."
    if not re.fullmatch(r"[A-Za-z0-9]+", username):
        return "Логин должен содержать только латинские буквы и цифры."
    return None
