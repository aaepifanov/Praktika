"""CLI (интерфейс командной строки) для хранилища паролей.

Собирает вместе entries (работа с записями), storage (работа с файлом)
и общается с пользователем через argparse и print.
"""

import argparse
import getpass
import sys
from pathlib import Path

from vault.entries import (
    add_entry,
    delete_entry,
    get_entry,
    list_services,
    update_entry,
)
from vault.errors import VaultError, VaultNotFoundError
from vault.storage import load_vault, save_vault, vault_exists


def build_parser() -> argparse.ArgumentParser:
    """Создаёт парсер аргументов командной строки.

    Returns:
        Настроенный экземпляр argparse.ArgumentParser.
    """
    parser = argparse.ArgumentParser(
        description="Учебное хранилище паролей",
    )
    parser.add_argument(
        "--vault",
        type=Path,
        default=Path("vault.json"),
        help="Путь к файлу хранилища (по умолчанию vault.json)",
    )
    parser.add_argument(
        "--action",
        choices=["add", "get", "list", "update", "delete"],
        required=True,
        help="Действие над хранилищем",
    )
    parser.add_argument(
        "--service",
        help="Имя сервиса (например, github)",
    )
    parser.add_argument(
        "--login",
        help="Логин",
    )
    return parser


def _read_password(prompt: str = "Пароль: ") -> str:
    """Запрашивает пароль без отображения в терминале.

    Args:
        prompt: Приглашение для ввода.

    Returns:
        Введённый пароль.
    """
    return getpass.getpass(prompt)


def main(argv: list[str] | None = None) -> int:
    """Точка входа CLI.

    Args:
        argv: Аргументы командной строки. Если None — берутся из sys.argv.

    Returns:
        Код возврата: 0 при успехе, 1 при ошибке, 130 при прерывании.
    """
    parser = build_parser()
    args = parser.parse_args(argv)

    try:
        vault_path: Path = args.vault

        # Загружаем существующее хранилище или создаём пустое
        if vault_exists(vault_path):
            vault = load_vault(vault_path)
        else:
            vault = {}
            if args.action != "add":
                raise VaultNotFoundError(
                    f"Хранилище не найдено: {vault_path}. "
                    "Сначала добавьте запись через --action add"
                )

        if args.action == "list":
            services = list_services(vault)
            if not services:
                print("Хранилище пусто")
            for name in services:
                print(name)

        elif args.action == "get":
            if not args.service:
                parser.error("Для get нужен --service")
            entry = get_entry(vault, args.service)
            print(f"login:    {entry['login']}")
            print(f"password: {entry['password']}")

        elif args.action == "add":
            if not args.service or not args.login:
                parser.error("Для add нужны --service и --login")
            new_password = _read_password("Пароль для сервиса: ")
            add_entry(vault, args.service, args.login, new_password)
            save_vault(vault_path, vault)
            print(f"Добавлено: {args.service}")

        elif args.action == "update":
            if not args.service:
                parser.error("Для update нужен --service")
            new_password = _read_password(
                "Новый пароль (Enter — не менять): "
            ) or None
            update_entry(
                vault,
                args.service,
                login=args.login,
                password=new_password,
            )
            save_vault(vault_path, vault)
            print(f"Обновлено: {args.service}")

        elif args.action == "delete":
            if not args.service:
                parser.error("Для delete нужен --service")
            delete_entry(vault, args.service)
            save_vault(vault_path, vault)
            print(f"Удалено: {args.service}")

    except VaultError as exc:
        print(f"Ошибка: {exc}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nПрервано пользователем", file=sys.stderr)
        return 130

    return 0