"""Тесты CLI, обработки ошибок и примеров конфигураций."""
import subprocess
import sys
import tomllib
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
EXAMPLES = ROOT / "examples"
EXIT_USAGE = 2


def run_cli(*args):
    """Запускает CLI в отдельном процессе и возвращает результат."""
    return subprocess.run(
        [sys.executable, "-m", "src.main", *args],
        cwd=ROOT,
        capture_output=True,
        text=True,
    )


def test_cli_translates_file(tmp_path):
    """CLI читает входной файл и записывает корректный TOML."""
    source = tmp_path / "input.cfg"
    output = tmp_path / "output.toml"
    source.write_text("(def PORT 8080.0);\n|PORT|\n", encoding="utf-8")

    proc = run_cli("-i", str(source), "-o", str(output))

    assert proc.returncode == 0
    assert output.exists()
    data = tomllib.loads(output.read_text(encoding="utf-8"))
    assert data == {"PORT": 8080.0}


def test_cli_examples(tmp_path):
    """Все примеры из examples/ дают ожидаемый TOML."""
    examples = sorted(EXAMPLES.glob("*.cfg"))
    assert examples
    for source in examples:
        output = tmp_path / (source.stem + ".toml")
        proc = run_cli("-i", str(source), "-o", str(output))
        assert proc.returncode == 0, proc.stderr
        expected = source.with_suffix(".toml")
        actual_data = tomllib.loads(output.read_text(encoding="utf-8"))
        expected_data = tomllib.loads(
            expected.read_text(encoding="utf-8")
        )
        assert actual_data == expected_data


def test_cli_missing_input(tmp_path):
    """Отсутствующий входной файл даёт понятную ошибку и код 1."""
    output = tmp_path / "output.toml"
    proc = run_cli("-i", str(tmp_path / "missing.cfg"), "-o", str(output))
    assert proc.returncode == 1
    assert "Ошибка чтения файла" in proc.stderr


def test_cli_syntax_error(tmp_path):
    """Синтаксическая ошибка выводится в stderr, код возврата 1."""
    source = tmp_path / "bad.cfg"
    output = tmp_path / "output.toml"
    source.write_text("(def PORT 8080.0)\n", encoding="utf-8")
    proc = run_cli("-i", str(source), "-o", str(output))
    assert proc.returncode == 1
    assert "Синтаксическая ошибка" in proc.stderr


def test_cli_undeclared_constant(tmp_path):
    """Обращение к необъявленной константе завершает работу с ошибкой."""
    source = tmp_path / "bad.cfg"
    output = tmp_path / "output.toml"
    source.write_text("|UNKNOWN|\n", encoding="utf-8")
    proc = run_cli("-i", str(source), "-o", str(output))
    assert proc.returncode == 1
    assert "не объявлена" in proc.stderr


def test_cli_write_error(tmp_path):
    """Ошибка записи выходного файла обрабатывается."""
    source = tmp_path / "input.cfg"
    source.write_text("(def A 1.0);\n|A|\n", encoding="utf-8")
    output = tmp_path / "no_such_dir" / "output.toml"
    proc = run_cli("-i", str(source), "-o", str(output))
    assert proc.returncode == 1
    assert "Ошибка записи файла" in proc.stderr


def test_cli_requires_arguments():
    """Без обязательных ключей CLI завершается с ошибкой argparse."""
    proc = run_cli("-i", "input.txt")
    assert proc.returncode == EXIT_USAGE
