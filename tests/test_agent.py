# Тесты агента (требуют запущенный Ollama)
"""
Запуск: uv run pytest tests/test_agent.py -v

Проверяют, что агент выполняет задачи и возвращает ожидаемый результат.
"""
from agent.agent import Agent


def test_agent_list_files():
    """Агент должен показать список файлов в проекте."""
    agent = Agent()
    task = "Покажи какие файлы есть в корне проекта (только имена, кратко)"
    output = agent.run(task, verbose=False)

    # Ответ должен содержать упоминание файлов/структуры (модель может перечислить разные пути)
    assert len(output) > 50
    assert any(
        x in output.lower()
        for x in ["main.py", "pyproject", "agent", "tests", "venv", "файл", "папк"]
    )


def test_agent_read_file():
    """Агент должен уметь прочитать файл и назвать имя проекта."""
    agent = Agent()
    task = "Прочитай содержимое файла pyproject.toml и скажи имя проекта"
    output = agent.run(task, verbose=False)

    assert "ai-agent" in output.lower()
