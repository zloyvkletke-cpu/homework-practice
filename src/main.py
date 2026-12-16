"""CLI-инструмент для трансляции конфигураций в TOML."""
import argparse
import sys
from typing import Any

import tomli_w

from src.parser import create_parser

EXIT_SUCCESS = 0
EXIT_FAILURE = 1
FILE_ENCODING = "utf-8"


def parse_args():
    """Парсит аргументы командной строки."""
    parser = argparse.ArgumentParser(
        description="Конвертер учебного конфигурационного языка в TOML."
    )
    parser.add_argument(
        "-i", "--input", required=True, help="Путь к входному файлу"
    )
    parser.add_argument(
        "-o", "--output", required=True, help="Путь к выходному TOML файлу"
    )
    return parser.parse_args()


def read_file(filepath):
    """Читает содержимое входного файла."""
    try:
        with open(filepath, "r", encoding=FILE_ENCODING) as file:
            return file.read()
    except (OSError, UnicodeDecodeError) as err:
        print(
            f"Ошибка чтения файла '{filepath}': {err}",
            file=sys.stderr,
        )
        sys.exit(EXIT_FAILURE)


def write_toml(filepath, data):
    """Записывает словарь в файл формата TOML."""
    try:
        with open(filepath, "wb") as file:
            tomli_w.dump(data, file)
        print(f"Успешно сохранено в {filepath}")
    except IOError as err:
        print(f"Ошибка записи файла: {err}", file=sys.stderr)
        sys.exit(EXIT_FAILURE)


def main():
    """Основная логика программы."""
    args = parse_args()
    content = read_file(args.input)
    
    parser = create_parser()
    try:
        transformer: Any = parser.parse(content)
        
        write_toml(args.output, transformer.results)
        sys.exit(EXIT_SUCCESS)
    except Exception as err:
        print(f"Синтаксическая ошибка: {err}", file=sys.stderr)
        sys.exit(EXIT_FAILURE)


if __name__ == "__main__":
    main()