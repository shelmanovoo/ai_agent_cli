# Инструменты (tools), доступные агенту
import subprocess
from pathlib import Path


class FileTools:

    @staticmethod
    def read_file(path: str) -> str:
        return Path(path).read_text()

    @staticmethod
    def write_file(path: str, content: str):
        Path(path).write_text(content)
        return "file saved"

    @staticmethod
    def list_files(path="."):
        return [str(p) for p in Path(path).rglob("*")]


class ShellTools:

    @staticmethod
    def run(command: str):
        result = subprocess.run(
            command,
            shell=True,
            capture_output=True,
            text=True
        )

        return result.stdout + result.stderr
