"""Тесты для проверки грамматики и вычислений."""
import pytest
from src.parser import create_parser


def test_numbers():
    """Тест парсинга чисел с плавающей точкой."""
    parser = create_parser()
    code = "(def PI 3.14);\n|PI|"
    result = parser.parse(code)
    assert result.results["PI"] == 3.14


def test_arrays():
    """Тест парсинга массивов."""
    parser = create_parser()
    code = "(def ARR list(1.0, 2.5, 3.));\n|ARR|"
    result = parser.parse(code)
    assert result.results["ARR"] == [1.0, 2.5, 3.0]


def test_nested_arrays():
    """Тест парсинга вложенных массивов."""
    parser = create_parser()
    code = "(def NESTED list(1.0, list(2.1, 2.2)));\n|NESTED|"
    result = parser.parse(code)
    assert result.results["NESTED"] == [1.0, [2.1, 2.2]]


def test_comments():
    """Тест игнорирования однострочных и многострочных комментариев."""
    parser = create_parser()
    code = (
        "*> Это однострочный комментарий\n"
        "{\n"
        "Это многострочный\n"
        "комментарий\n"
        "}\n"
        "(def VAL 9.99);\n"
        "|VAL|"
    )
    result = parser.parse(code)
    assert result.results["VAL"] == 9.99


def test_undeclared_constant():
    """Тест выброса ошибки при обращении к несуществующей константе."""
    parser = create_parser()
    code = "|UNDEFINED|"
    with pytest.raises(ValueError, match="не объявлена"):
        parser.parse(code)