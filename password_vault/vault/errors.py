"""Исключения хранилища паролей.

Все ошибки приложения наследуются от VaultError. Это позволяет
в CLI ловить одним except VaultError любую «ожидаемую» ошибку
и показывать пользователю понятное сообщение.
"""


class VaultError(Exception):
    """Базовое исключение всех ошибок хранилища."""


class VaultNotFoundError(VaultError):
    """Файл хранилища не найден."""


class EntryNotFoundError(VaultError):
    """Запись с указанным сервисом не найдена."""


class EntryAlreadyExistsError(VaultError):
    """Запись с таким сервисом уже существует."""


class EmptyFieldError(VaultError):
    """Обязательное поле пустое."""