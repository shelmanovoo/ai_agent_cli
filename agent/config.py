# Конфигурация агента (переменные окружения, настройки)
import os
from dotenv import load_dotenv

load_dotenv()

# Ollama: local, без API-ключа
MODEL = os.getenv("MODEL", "qwen3:latest")
BASE_URL = os.getenv("OLLAMA_BASE_URL", "http://localhost:11434/v1")
