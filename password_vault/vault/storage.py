'''Загрузка и сохранение хранилища на диск.
Пока файл хранится в открытом JSON. На следующем шаге добавим шифрование.
'''

import json
from pathlib import Path

from vault.errors import VaultNotFoundError


def vault_exists(path: Path) -> bool:
    '''Проверяет, существует ли непустой файл хранилища.
    Args:
        path: Путь к файлу хранилища.
    Returns:
        True, если файл существует и его размер больше 0 байт.
    '''
    return path.is_file() and path.stat().st_size > 0


def load_vault(path: Path) -> dict:
    '''Читает хранилище из JSON-файла.
    Args:
        path: Путь к файлу хранилища.
    Returns:
        Словарь записей.
    Raises:
        VaultNotFoundError: Если файла нет или он пуст.
        ValueError: Если файл содержит некорректный JSON.
    '''
    if not vault_exists(path):
        raise VaultNotFoundError(f"Хранилище не найдено: {path}")
    text = path.read_text(encoding="utf-8")
    try:
        return json.loads(text)
    except json.JSONDecodeError as exc:
        raise ValueError(f"Файл хранилища повреждён: {path}") from exc


def save_vault(path: Path, data: dict) -> None:
    '''Сохраняет хранилище в JSON-файл.
    Запись атомарная: сначала во временный файл, затем замена.
    Это защищает от потери данных, если программа упадёт
    во время записи.
    Args:
        path: Путь к файлу хранилища.
        data: Словарь записей.
    '''
    text = json.dumps(data, ensure_ascii=False, indent=2)
    tmp_path = path.with_suffix(path.suffix + ".tmp")
    tmp_path.write_text(text, encoding="utf-8")
    tmp_path.replace(path)