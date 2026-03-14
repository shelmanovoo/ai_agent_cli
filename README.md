# AI Agent

Coding-агент на Python с поддержкой Ollama. Выполняет задачи, вызывая инструменты: чтение файлов, список директорий, выполнение команд в терминале.

## Возможности

- **ReAct-цикл** — агент планирует, вызывает инструменты, получает результаты и формирует ответ
- **Ollama** — работает с локальными моделями (qwen3, deepseek-r1 и др.) без API-ключа
- **Инструменты:** `list_files`, `read_file`, `run_shell`
- **Индикатор «Думаю...»** — спиннер во время ожидания ответа LLM

## Требования

- Python 3.10+
- [Ollama](https://ollama.com/) с установленной моделью (например, `qwen3:latest`)

## Установка

```bash
# Клонировать репозиторий
git clone https://github.com/username/ai-agent.git
cd ai-agent

# Установить зависимости (uv)
uv sync
```

## Запуск

```bash
# Убедись, что Ollama запущен (ollama serve)
uv run python main.py
```

## Конфигурация

Файл `.env` в корне проекта:

```
MODEL=qwen3:latest
OLLAMA_BASE_URL=http://localhost:11434/v1
```

## Примеры задач

- «Покажи какие файлы есть в проекте»
- «Прочитай pyproject.toml и скажи имя проекта»
- «Выполни команду ls -la»

## Тесты

### Запуск

```bash
# Быстрые тесты (без LLM, ~1 с)
uv run pytest tests/test_tools.py -v

# Тесты агента с простыми проверками (нужен Ollama, ~2–5 мин)
uv run pytest tests/test_agent.py -v

# Тесты с DeepEval (LLM-оценка качества, ~4–5 мин)
# Нужны: ollama pull llama3.2:3b, uv sync --extra dev
uv run --extra dev deepeval test run tests/test_agent_deepeval.py
```

### Описание тестов

| # | Тест | Файл | Тип | Задача / Проверка | LLM |
|---|------|------|-----|-------------------|-----|
| 1 | `test_list_files` | test_tools | pytest | `list_files(".")` возвращает main.py, pyproject.toml | нет |
| 2 | `test_read_file` | test_tools | pytest | `read_file("pyproject.toml")` содержит ai-agent, openai | нет |
| 3 | `test_run_shell` | test_tools | pytest | `run_shell("echo hello")` возвращает hello | нет |
| 4 | `test_agent_list_files` | test_agent | pytest | Агент показывает файлы в корне проекта | да (qwen3) |
| 5 | `test_agent_read_file` | test_agent | pytest | Агент читает pyproject.toml и называет ai-agent | да (qwen3) |
| 6 | `test_agent_list_files_deepeval` | test_agent_deepeval | DeepEval | Список файлов — GEval проверяет упоминание main.py, agent, tests | да (qwen3 + llama3.2) |
| 7 | `test_agent_read_file_deepeval` | test_agent_deepeval | DeepEval | Имя проекта — GEval проверяет наличие ai-agent | да (qwen3 + llama3.2) |
| 8 | `test_agent_run_command_deepeval` | test_agent_deepeval | DeepEval | pwd — GEval проверяет наличие пути в ответе | да (qwen3 + llama3.2) |
| 9 | `test_agent_dependencies_deepeval` | test_agent_deepeval | DeepEval | Зависимости — GEval проверяет openai, dotenv | да (qwen3 + llama3.2) |

### Test Results (ожидаемый результат)

| Файл | Тестов | Pass | Fail | Время |
|------|--------|------|------|-------|
| test_tools.py | 3 | 3 | 0 | ~0.2 с |
| test_agent.py | 2 | 2 | 0 | ~2–5 мин |
| test_agent_deepeval.py | 4 | 4 | 0 | ~4–5 мин |
| **Итого** | **9** | **9** | **0** | ~7–10 мин |

### DeepEval: метрики и пороги

| Тест | Метрика | Порог | Описание |
|------|----------|-------|----------|
| test_agent_list_files_deepeval | ContainsFileInfo [GEval] | 0.2 | Ответ содержит main.py, pyproject.toml, agent, tests или описание структуры |
| test_agent_read_file_deepeval | ProjectNameCorrect [GEval] | 0.2 | Ответ содержит ai-agent |
| test_agent_run_command_deepeval | ContainsPath [GEval] | 0.2 | Ответ содержит путь к директории |
| test_agent_dependencies_deepeval | ContainsDependencies [GEval] | 0.2 | Ответ содержит openai, python-dotenv или dotenv |

## Структура проекта

```
ai-agent/
├── main.py           # Точка входа
├── agent/
│   ├── agent.py      # Логика агента, ReAct-цикл
│   ├── config.py     # Конфигурация (MODEL, BASE_URL)
│   └── tools.py      # FileTools, ShellTools
├── tests/
│   ├── test_tools.py        # Тесты инструментов
│   ├── test_agent.py        # Тесты агента (простые)
│   └── test_agent_deepeval.py  # Тесты с DeepEval
└── pyproject.toml
```

## Лицензия

MIT
