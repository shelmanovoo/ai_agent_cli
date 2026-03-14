# Быстрые тесты инструментов (без LLM)
"""Запуск: uv run pytest tests/test_tools.py -v"""
from agent.tools import FileTools, ShellTools


def test_list_files():
    """list_files возвращает список файлов."""
    files = FileTools.list_files(".")
    assert len(files) > 0
    assert any("main.py" in f for f in files)
    assert any("pyproject.toml" in f for f in files)


def test_read_file():
    """read_file читает содержимое."""
    content = FileTools.read_file("pyproject.toml")
    assert "ai-agent" in content
    assert "openai" in content


def test_run_shell():
    """run_shell выполняет команду."""
    result = ShellTools.run("echo hello")
    assert "hello" in result
