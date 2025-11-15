#!/usr/bin/env python3
# -*- coding: utf-8 -*-

from pathlib import Path
from bin.my_classes import FileValidator
from bin.my_function import fFileHash

# Укажите начальную директорию
root_path = Path(r"D:\~TMP\SRC")  # Например: Path.home() / "Documents" или r"C:\Users\user\MyFolder"

def get_relative_path_components(root_dir: Path):
    """
    Возвращает список списков: каждый внутренний список — это компоненты
    относительного пути одного файла относительно root_dir.
    """
    root_dir = root_dir.resolve()  # приводим к абсолютному пути для надёжности
    components_list = []

    if not root_dir.is_dir():
        raise ValueError(f"'{root_dir}' не является директорией.")

    for file_path in root_dir.rglob("*"):
        if file_path.is_file():
            # Получаем относительный путь
            rel_path = file_path.relative_to(root_dir)
            # Разбиваем на компоненты (это кортеж, но можно сделать списком)
            components = list(rel_path.parts)
            components_list.append(components)

    return components_list

if __name__ == "__main__":
    try:
        all_components = get_relative_path_components(begin_path)
        # Вывод для проверки
        for comp in all_components:
            print(comp)
    except Exception as e:
        print(f"Ошибка: {e}")