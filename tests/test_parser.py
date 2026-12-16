"""Тесты грамматики и вычислений учебного конфигурационного языка."""
from pathlib import Path

import pytest
from lark.exceptions import LarkError

from src.parser import create_parser

EXAMPLES_DIR = Path(__file__).resolve().parents[1] / "examples"


def eval_config(code):
    """Разбирает текст конфигурации и возвращает результаты."""
    parser = create_parser()
    result = parser.parse(code)
    return result.results


def test_numbers():
    """Тест парсинга чисел с плавающей точкой и без дробной части."""
    code = "(def PI 3.14);\n(def ROUND 100.);\n|PI|\n|ROUND|"
    result = eval_config(code)
    assert result == {"PI": 3.14, "ROUND": 100.0}


def test_arrays():
    """Тест парсинга плоских массивов, включая пустой массив."""
    code = (
        "(def ARR list(1.0, 2.5, 3.));\n"
        "(def EMPTY list());\n"
        "|ARR|\n"
        "|EMPTY|"
    )
    result = eval_config(code)
    assert result == {"ARR": [1.0, 2.5, 3.0], "EMPTY": []}


def test_nested_arrays():
    """Тест парсинга вложенных массивов."""
    code = "(def NESTED list(1.0, list(2.1, list(2.2))));\n|NESTED|"
    result = eval_config(code)
    assert result["NESTED"] == [1.0, [2.1, [2.2]]]


def test_names():
    """Тест допустимых имён: буквы латиницы и подчёркивания."""
    code = (
        "(def _max_speed 12.5);\n"
        "(def HttpPort 80.);\n"
        "|_max_speed|\n"
        "|HttpPort|"
    )
    result = eval_config(code)
    assert result == {"_max_speed": 12.5, "HttpPort": 80.0}


def test_comments():
    """Тест игнорирования однострочных и многострочных комментариев."""
    code = (
        "*> Это однострочный комментарий\n"
        "{\n"
        "Это многострочный\n"
        "комментарий\n"
        "}\n"
        "(def VAL 9.99);\n"
        "*> Комментарий перед вычислением\n"
        "|VAL|"
    )
    result = eval_config(code)
    assert result == {"VAL": 9.99}


def test_eval_order_and_selection():
    """Вычисляются только запрошенные константы в порядке вызова."""
    code = "(def A 1.0);\n(def B 2.0);\n|B|\n|A|\n|B|"
    result = eval_config(code)
    assert result == {"B": 2.0, "A": 1.0}
    assert list(result) == ["B", "A"]


def test_empty_program():
    """Программа из одних комментариев даёт пустой результат."""
    assert eval_config("*> только комментарий\n") == {}


def test_undeclared_constant():
    """Тест выброса ошибки при обращении к несуществующей константе."""
    with pytest.raises(ValueError, match="не объявлена"):
        eval_config("|UNDEFINED|")


def test_eval_before_definition():
    """Константа должна быть объявлена до её вычисления."""
    with pytest.raises(ValueError, match="не объявлена"):
        eval_config("|LATE|\n(def LATE 1.0);")


@pytest.mark.parametrize(
    "code",
    [
        "(def A 1.0)\n|A|",
        "(def A 5);\n|A|",
        "(def A1 5.0);\n|A1|",
        "(def 1A 5.0);",
        "(def A list(1.0 2.0));",
        "(def A list(1.0,));",
        "|A",
        "(def A 1.0);\n|B|",
    ],
)
def test_invalid_programs(code):
    """Синтаксически и семантически неверные программы отклоняются."""
    with pytest.raises((ValueError, LarkError)):
        eval_config(code)
