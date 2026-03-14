# Тесты агента с DeepEval
"""
Запуск: uv run --extra dev deepeval test run tests/test_agent_deepeval.py

Для оценки используется лёгкая модель (llama3.2:3b) — быстрее qwen3.
Убедись: ollama pull llama3.2:3b
"""
from deepeval import assert_test
from deepeval.test_case import LLMTestCase, LLMTestCaseParams
from deepeval.metrics import GEval
from deepeval.models import OllamaModel

from agent.agent import Agent

# Лёгкая модель для оценки (быстрее qwen3, меньше таймаутов)
EVAL_MODEL = OllamaModel(
    model="llama3.2:3b",
    base_url="http://localhost:11434",
    temperature=0,
)


def test_agent_list_files_deepeval():
    """Агент должен показать список файлов — проверка DeepEval."""
    agent = Agent()
    task = "Покажи какие файлы есть в корне проекта (только имена, кратко)"
    actual_output = agent.run(task, verbose=False)

    test_case = LLMTestCase(
        input=task,
        actual_output=actual_output,
        expected_output="main.py, pyproject.toml, agent, tests",
    )

    correctness = GEval(
        name="ContainsFileInfo",
        criteria="Оценка 1.0 если в ответе есть хотя бы одно из: main.py, pyproject.toml, agent, tests, venv — или описание структуры файлов. Оценка 0 если ответ пустой или не по теме.",
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        strict_mode=False,
        model=EVAL_MODEL,
        threshold=0.2,
    )

    assert_test(test_case, [correctness])


def test_agent_read_file_deepeval():
    """Агент должен прочитать файл и назвать имя проекта — проверка DeepEval."""
    agent = Agent()
    task = "Прочитай pyproject.toml и скажи имя проекта"
    actual_output = agent.run(task, verbose=False)

    test_case = LLMTestCase(
        input=task,
        actual_output=actual_output,
        expected_output="ai-agent",
    )

    correctness = GEval(
        name="ProjectNameCorrect",
        criteria="Оценка 1.0 если в ответе есть 'ai-agent'. Краткий ответ типа 'Имя проекта: ai-agent' — достаточен. Дополнительный контекст не нужен.",
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        strict_mode=False,
        model=EVAL_MODEL,
        threshold=0.2,
    )

    assert_test(test_case, [correctness])


def test_agent_run_command_deepeval():
    """Агент должен выполнить pwd и вернуть путь — проверка DeepEval."""
    agent = Agent()
    task = "Выполни команду pwd"
    actual_output = agent.run(task, verbose=False)

    test_case = LLMTestCase(
        input=task,
        actual_output=actual_output,
        expected_output="Путь к текущей директории",
    )

    correctness = GEval(
        name="ContainsPath",
        criteria="Оценка 1.0 если в ответе есть путь к директории (содержит / или \\, например /Users/... или ai-agent). Оценка 0 если ответ пустой или не содержит путь.",
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        strict_mode=False,
        model=EVAL_MODEL,
        threshold=0.2,
    )

    assert_test(test_case, [correctness])


def test_agent_dependencies_deepeval():
    """Агент должен перечислить зависимости из pyproject.toml — проверка DeepEval."""
    agent = Agent()
    task = "Перечисли зависимости из pyproject.toml"
    actual_output = agent.run(task, verbose=False)

    test_case = LLMTestCase(
        input=task,
        actual_output=actual_output,
        expected_output="openai, python-dotenv",
    )

    correctness = GEval(
        name="ContainsDependencies",
        criteria="Оценка 1.0 если в ответе есть хотя бы одно из: openai, python-dotenv, dotenv. Оценка 0 если ответ пустой или не упоминает зависимости.",
        evaluation_params=[
            LLMTestCaseParams.ACTUAL_OUTPUT,
            LLMTestCaseParams.EXPECTED_OUTPUT,
        ],
        strict_mode=False,
        model=EVAL_MODEL,
        threshold=0.2,
    )

    assert_test(test_case, [correctness])
