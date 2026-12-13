'''Операции над записями в хранилище (в памяти).
Все функции работают со словарём вида:
    {
        "github": {"login": "user", "password": "secret"},
        "mail":   {"login": "me@mail.ru", "password": "qwerty"},
    }
Функции изменяют переданный словарь на месте (in-place)
и НЕ трогают файлы — за это отвечает storage.py.
'''

from vault.errors import (
    EmptyFieldError,
    EntryAlreadyExistsError,
    EntryNotFoundError,
)


def _require(value: str, field: str) -> None:
    '''Проверяет, что поле не пустое.
    Args:
        value: Значение поля.
        field: Имя поля (для сообщения об ошибке).
    Raises:
        EmptyFieldError: Если значение пустое или состоит из пробелов.
    '''
    if not value or not value.strip():
        raise EmptyFieldError(f"Поле '{field}' не может быть пустым")


def add_entry(vault: dict, service: str, login: str, password: str) -> None:
    '''Добавляет запись в хранилище (изменяет vault на месте).
    Args:
        vault: Словарь записей.
        service: Имя сервиса (например, "github").
        login: Логин.
        password: Пароль.
    Raises:
        EmptyFieldError: Если одно из полей пустое.
        EntryAlreadyExistsError: Если сервис уже есть в хранилище.
    '''
    _require(service, "service")
    _require(login, "login")
    _require(password, "password")
    if service in vault:
        raise EntryAlreadyExistsError(f"Сервис '{service}' уже существует")
    vault[service] = {"login": login, "password": password}


def get_entry(vault: dict, service: str) -> dict:
    '''Возвращает запись по имени сервиса.
    Args:
        vault: Словарь записей.
        service: Имя сервиса.
    Returns:
        Словарь {"login": ..., "password": ...}.
    Raises:
        EntryNotFoundError: Если сервиса нет в хранилище.
    '''
    if service not in vault:
        raise EntryNotFoundError(f"Сервис '{service}' не найден")
    return vault[service]


def list_services(vault: dict) -> list[str]:
    '''Возвращает отсортированный список имён сервисов.
    Пароли не возвращаются — это осознанно, ради безопасности.
    Args:
        vault: Словарь записей.
    Returns:
        Отсортированный список имён сервисов.
    '''
    return sorted(vault.keys())


def update_entry(vault: dict, service: str, login: str | None = None, password: str | None = None) -> None:
    '''Обновляет логин и/или пароль существующей записи.
    Args:
        vault: Словарь записей.
        service: Имя сервиса.
        login: Новый логин. None — не менять.
        password: Новый пароль. None — не менять.
    Raises:
        EntryNotFoundError: Если сервиса нет в хранилище.
        EmptyFieldError: Если переданное поле пустое.
    '''
    entry = get_entry(vault, service)
    if login is not None:
        _require(login, "login")
        entry["login"] = login
    if password is not None:
        _require(password, "password")
        entry["password"] = password


def delete_entry(vault: dict, service: str) -> None:
    '''Удаляет запись по имени сервиса.
    Args:
        vault: Словарь записей.
        service: Имя сервиса.
    Raises:
        EntryNotFoundError: Если сервиса нет в хранилище.
    '''
    if service not in vault:
        raise EntryNotFoundError(f"Сервис '{service}' не найден")
    del vault[service]