# Основная логика AI-агента
import json
import re
import sys
import threading

from openai import OpenAI
from .config import MODEL, BASE_URL
from .tools import FileTools, ShellTools

# Инструкция для ReAct (модели без tool calling)
TOOLS_PROMPT = """
У тебя есть инструменты. Чтобы вызвать — выведи ТОЛЬКО тег в одну строку:
<tool_call>{"name": "ИМЯ", "arguments": {...}}</tool_call>

Инструменты:
- list_files — список файлов. Пример: <tool_call>{"name": "list_files", "arguments": {"path": "."}}</tool_call>
- run_shell — команда в терминале. Пример: <tool_call>{"name": "run_shell", "arguments": {"command": "ls -la"}}</tool_call>
- read_file — прочитать файл. Пример: <tool_call>{"name": "read_file", "arguments": {"path": "README.md"}}</tool_call>

ВАЖНО: для списка файлов используй list_files или run_shell с "ls -la". Выводи только один <tool_call> за раз.
"""


def _thinking_indicator(stop_event: threading.Event) -> None:
    """Спиннер в отдельном потоке, пока LLM думает."""
    chars = "⠋⠙⠹⠸⠼⠴⠦⠧⠇⠏"
    i = 0
    while not stop_event.is_set():
        sys.stdout.write(f"\r  {chars[i % len(chars)]} Думаю... ")
        sys.stdout.flush()
        i += 1
        stop_event.wait(0.1)


class Agent:

    def __init__(self):
        self.client = OpenAI(base_url=BASE_URL, api_key="ollama")
        self.file_tools = FileTools()
        self.shell_tools = ShellTools()

    def _execute_tool(self, name: str, arguments: dict) -> str:
        """Выполнить инструмент и вернуть результат как строку."""
        try:
            if name == "list_files":
                result = self.file_tools.list_files(arguments.get("path", "."))
                return "\n".join(result) if result else "(пусто)"
            if name == "read_file":
                return self.file_tools.read_file(arguments["path"])
            if name == "run_shell":
                return self.shell_tools.run(arguments["command"])
            return f"Неизвестный инструмент: {name}"
        except Exception as e:
            return f"Ошибка: {e}"

    def _parse_tool_calls(self, text: str) -> list[dict]:
        """Извлечь вызовы инструментов из ответа LLM."""
        valid_names = {"list_files", "read_file", "run_shell"}
        calls = []

        # 1. Формат <tool_call>{"name": "...", "arguments": {...}}</tool_call>
        for m in re.findall(r"<tool_call>\s*(\{.*?\})\s*</tool_call>", text, re.DOTALL):
            try:
                data = json.loads(m)
                if data.get("name") in valid_names:
                    calls.append(data)
            except json.JSONDecodeError:
                pass

        # 2. Fallback: ищем JSON в ```json ... ``` или сырой JSON
        if not calls:
            for block in re.findall(r"```(?:json)?\s*(\{.*?\})\s*```", text, re.DOTALL):
                try:
                    data = json.loads(block.strip())
                    if data.get("name") in valid_names:
                        calls.append(data)
                        break
                except json.JSONDecodeError:
                    pass
            if not calls:
                # Сырой JSON в тексте
                for m in re.findall(r'\{"name"\s*:\s*"(list_files|read_file|run_shell)"\s*,\s*"arguments"\s*:\s*(\{[^}]*\})\}', text):
                    try:
                        calls.append({"name": m[0], "arguments": json.loads(m[1])})
                        break
                    except json.JSONDecodeError:
                        pass

        return calls

    def ask_llm(self, messages: list):
        stop_event = threading.Event()
        spinner = threading.Thread(target=_thinking_indicator, args=(stop_event,))
        spinner.start()

        try:
            response = self.client.chat.completions.create(
                model=MODEL,
                messages=messages,
            )
            return response.choices[0].message.content or ""
        finally:
            stop_event.set()
            spinner.join()
            sys.stdout.write("\r" + " " * 30 + "\r")
            sys.stdout.flush()

    def run(self, task: str, verbose: bool = True):
        if verbose:
            print("TASK:", task)

        system = f"Ты coding-agent. Выполняй задачи, вызывая инструменты. Отвечай кратко по-русски.{TOOLS_PROMPT}"
        messages = [
            {"role": "system", "content": system},
            {"role": "user", "content": task},
        ]
        max_steps = 10

        for _ in range(max_steps):
            content = self.ask_llm(messages)
            tool_calls = self._parse_tool_calls(content)

            if tool_calls:
                results = []
                for call in tool_calls:
                    name = call.get("name", "")
                    args = call.get("arguments", {})
                    if not name:
                        continue
                    if verbose:
                        print(f"  → {name}({args})")
                    result = self._execute_tool(name, args)
                    if verbose:
                        print(f"    {result[:200]}{'...' if len(result) > 200 else ''}")
                    results.append(f"{name}: {result}")
                messages.append({"role": "assistant", "content": content})
                messages.append({"role": "user", "content": f"[Результаты]\n" + "\n\n".join(results) + "\n\nПродолжи выполнение. Если задача выполнена — дай итоговый ответ пользователю."})
            else:
                if verbose:
                    print("\nRESULT:\n", content)
                return content

        return "Превышено число шагов."
