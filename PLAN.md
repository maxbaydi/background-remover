# Background Remover — План реализации

> **Для агентов:** Перед началом работы обязательно прочитай `AGENTS.md`. Каждый таск выполняется строго по порядку. Каждый шаг покрывается тестами. Все ошибки и находки фиксируются в `DEV_LOG.md`.

**Цель:** Локальное веб-приложение для удаления фона с изображений на базе open-source ML-моделей с drag & drop интерфейсом продакшен-качества.

**Архитектура:** Python FastAPI бэкенд для ML-инференса (rembg + BiRefNet), React + Vite фронтенд с Tailwind CSS. Бэкенд обрабатывает изображения через ONNX Runtime, фронтенд предоставляет минималистичный, но полноценный UI с drag & drop, предпросмотром до/после, выбором модели и скачиванием результата.

**Технологический стек:**

| Слой | Технология | Версия | Назначение |
|------|-----------|--------|------------|
| Runtime | Python | 3.12+ | ML-инференс, API |
| API Framework | FastAPI | 0.115+ | REST API |
| ASGI Server | Uvicorn | 0.34+ | HTTP-сервер |
| ML Library | rembg | 2.0.74+ | Удаление фона (BiRefNet, IS-Net, U2-Net) |
| ONNX Runtime | onnxruntime / onnxruntime-directml | 1.21+ | Инференс моделей (CPU/GPU) |
| Image Processing | Pillow | 11+ | Обработка изображений |
| Frontend Runtime | Node.js | 22 LTS | Сборка фронтенда |
| UI Framework | React | 19 | Компоненты UI |
| Build Tool | Vite | 6+ | Сборка и HMR |
| Language | TypeScript | 5.7+ | Типизация фронтенда |
| CSS | Tailwind CSS | 4+ | Стили |
| UI Kit | shadcn/ui | latest | Готовые компоненты |
| Drag & Drop | react-dropzone | 14+ | Загрузка файлов |
| Анимации | framer-motion | 12+ | Плавные переходы |
| Тесты Backend | pytest + httpx | latest | Unit/Integration тесты |
| Тесты Frontend | Vitest + RTL | latest | Unit/Component тесты |
| Тесты E2E | Playwright | latest | End-to-end тесты |

---

## Модели ML

Приложение поддерживает несколько моделей через rembg. Модели ранжированы по качеству:

| Модель | ID в rembg | Качество | Скорость | Специализация |
|--------|-----------|----------|----------|---------------|
| **BiRefNet General** | `birefnet-general` | Превосходное (SOTA) | ~1.4с | Универсальная, лучшие края |
| **BiRefNet Portrait** | `birefnet-portrait` | Превосходное | ~1.4с | Портреты, волосы |
| **IS-Net General** | `isnet-general-use` | Хорошее | ~1.1с | Общие объекты |
| **U2-Net** | `u2net` | Приемлемое | ~0.8с | Базовое удаление |
| **U2-Net Human** | `u2net_human_seg` | Хорошее | ~0.8с | Люди |
| **BRIA RMBG** | `bria-rmbg` | Отличное | ~1.0с | Коммерческие фото |
| **Silueta** | `silueta` | Приемлемое | ~0.5с | Быстрая обработка |

**Модель по умолчанию:** `birefnet-general` — лучшее качество на 2025 год (94% точность на волосах, 78% на прозрачных объектах по бенчмаркам).

---

## Структура проекта

```
background_remover/
├── backend/
│   ├── app/
│   │   ├── __init__.py
│   │   ├── main.py                    # FastAPI приложение, CORS, lifespan
│   │   ├── config.py                  # Конфигурация через переменные окружения
│   │   ├── api/
│   │   │   ├── __init__.py
│   │   │   ├── router.py             # Агрегация роутеров
│   │   │   ├── health.py             # Health check эндпоинт
│   │   │   └── remove_bg.py          # Эндпоинты удаления фона
│   │   ├── services/
│   │   │   ├── __init__.py
│   │   │   ├── background_remover.py  # Бизнес-логика удаления фона
│   │   │   ├── image_processor.py     # Пре/пост-обработка изображений
│   │   │   └── model_manager.py       # Загрузка и кеширование моделей
│   │   ├── schemas/
│   │   │   ├── __init__.py
│   │   │   └── api_models.py          # Pydantic модели запросов/ответов
│   │   └── utils/
│   │       ├── __init__.py
│   │       ├── constants.py           # Константы приложения
│   │       └── validators.py          # Валидация файлов
│   ├── tests/
│   │   ├── __init__.py
│   │   ├── conftest.py                # Фикстуры pytest
│   │   ├── test_api/
│   │   │   ├── __init__.py
│   │   │   ├── test_health.py
│   │   │   └── test_remove_bg.py
│   │   ├── test_services/
│   │   │   ├── __init__.py
│   │   │   ├── test_background_remover.py
│   │   │   ├── test_image_processor.py
│   │   │   └── test_model_manager.py
│   │   ├── test_utils/
│   │   │   ├── __init__.py
│   │   │   └── test_validators.py
│   │   └── fixtures/
│   │       └── images/                # Тестовые изображения (генерируются в conftest)
│   ├── requirements.txt
│   ├── requirements-dev.txt
│   └── .env.example
├── frontend/
│   ├── src/
│   │   ├── components/
│   │   │   ├── ui/                    # shadcn/ui компоненты
│   │   │   ├── drop-zone.tsx          # Drag & drop зона загрузки
│   │   │   ├── image-preview.tsx      # Превью до/после со слайдером
│   │   │   ├── model-selector.tsx     # Выбор ML модели
│   │   │   ├── processing-status.tsx  # Статус обработки
│   │   │   ├── download-panel.tsx     # Панель скачивания результата
│   │   │   ├── error-display.tsx      # Отображение ошибок
│   │   │   └── app-header.tsx         # Заголовок приложения
│   │   ├── hooks/
│   │   │   ├── use-background-removal.ts  # Хук обработки изображения
│   │   │   ├── use-file-upload.ts         # Хук загрузки файлов
│   │   │   └── use-image-comparison.ts    # Хук сравнения до/после
│   │   ├── services/
│   │   │   └── api-client.ts          # HTTP-клиент для бэкенда
│   │   ├── types/
│   │   │   └── index.ts              # TypeScript типы
│   │   ├── lib/
│   │   │   ├── constants.ts           # Константы фронтенда
│   │   │   └── utils.ts              # Утилиты (cn, форматирование)
│   │   ├── App.tsx                    # Корневой компонент
│   │   ├── App.css                    # Глобальные стили
│   │   └── main.tsx                   # Точка входа
│   ├── tests/
│   │   ├── setup.ts                   # Настройка тестов
│   │   ├── components/
│   │   │   ├── drop-zone.test.tsx
│   │   │   ├── image-preview.test.tsx
│   │   │   ├── model-selector.test.tsx
│   │   │   ├── processing-status.test.tsx
│   │   │   └── download-panel.test.tsx
│   │   ├── hooks/
│   │   │   ├── use-background-removal.test.ts
│   │   │   └── use-file-upload.test.ts
│   │   └── services/
│   │       └── api-client.test.ts
│   ├── e2e/
│   │   ├── background-removal.spec.ts
│   │   └── drag-and-drop.spec.ts
│   ├── index.html
│   ├── package.json
│   ├── tsconfig.json
│   ├── tsconfig.app.json
│   ├── tsconfig.node.json
│   ├── vite.config.ts
│   ├── tailwind.config.ts
│   ├── components.json               # shadcn/ui конфигурация
│   └── playwright.config.ts
├── .env.example
├── .gitignore
├── PLAN.md
├── AGENTS.md
└── DEV_LOG.md
```

---

## Task 1: Инициализация проекта и инфраструктура

### Task 1.1: Git-репозиторий и корневые файлы

**Файлы:**
- Создать: `.gitignore`
- Создать: `.env.example`

- [ ] **Шаг 1:** Инициализировать git-репозиторий (`git init`)
- [ ] **Шаг 2:** Создать `.gitignore` со следующими правилами:

```gitignore
# Python
__pycache__/
*.py[cod]
*.egg-info/
dist/
.venv/
venv/

# Node
node_modules/
dist/

# Environment
.env
.env.local

# IDE
.vscode/
.idea/

# OS
.DS_Store
Thumbs.db

# Models cache
.u2net/

# Test artifacts
htmlcov/
.coverage
.pytest_cache/
coverage/
playwright-report/

# Temp
*.tmp
*.log
```

- [ ] **Шаг 3:** Создать `.env.example`:

```env
# Backend
BACKEND_HOST=127.0.0.1
BACKEND_PORT=8000
ALLOWED_ORIGINS=http://localhost:5173
MAX_FILE_SIZE_MB=20
DEFAULT_MODEL=birefnet-general
LOG_LEVEL=info

# Frontend
VITE_API_URL=http://localhost:8000
```

- [ ] **Шаг 4:** Коммит: `init: project structure and configuration`

---

### Task 1.2: Backend — инициализация Python-проекта

**Файлы:**
- Создать: `backend/requirements.txt`
- Создать: `backend/requirements-dev.txt`
- Создать: `backend/.env.example`

- [ ] **Шаг 1:** Создать директорию `backend/` и файлы зависимостей

`backend/requirements.txt`:
```txt
fastapi>=0.115.0
uvicorn[standard]>=0.34.0
rembg[cpu]>=2.0.74
pillow>=11.0.0
python-dotenv>=1.0.0
python-multipart>=0.0.18
```

`backend/requirements-dev.txt`:
```txt
-r requirements.txt
pytest>=8.3.0
pytest-asyncio>=0.24.0
httpx>=0.28.0
pytest-cov>=6.0.0
```

- [ ] **Шаг 2:** Создать виртуальное окружение и установить зависимости:

```bash
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements-dev.txt
```

- [ ] **Шаг 3:** Создать структуру пакетов (все `__init__.py`):

```
backend/app/__init__.py
backend/app/api/__init__.py
backend/app/services/__init__.py
backend/app/schemas/__init__.py
backend/app/utils/__init__.py
backend/tests/__init__.py
backend/tests/test_api/__init__.py
backend/tests/test_services/__init__.py
backend/tests/test_utils/__init__.py
```

- [ ] **Шаг 4:** Коммит: `init(backend): python project with dependencies`

---

### Task 1.3: Frontend — инициализация React + Vite + TypeScript

**Файлы:**
- Создать: `frontend/` (через `npm create vite`)
- Модифицировать: `frontend/package.json`
- Модифицировать: `frontend/vite.config.ts`

- [ ] **Шаг 1:** Создать проект Vite:

```bash
npm create vite@latest frontend -- --template react-ts
cd frontend
npm install
```

- [ ] **Шаг 2:** Установить зависимости:

```bash
npm install react-dropzone framer-motion clsx tailwind-merge lucide-react
npm install -D tailwindcss @tailwindcss/vite
```

- [ ] **Шаг 3:** Настроить Tailwind CSS v4 в `vite.config.ts`:

```typescript
import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import tailwindcss from "@tailwindcss/vite";
import path from "path";

export default defineConfig({
  plugins: [react(), tailwindcss()],
  resolve: {
    alias: {
      "@": path.resolve(__dirname, "./src"),
    },
  },
  server: {
    port: 5173,
    proxy: {
      "/api": {
        target: "http://localhost:8000",
        changeOrigin: true,
      },
    },
  },
});
```

- [ ] **Шаг 4:** Инициализировать shadcn/ui:

```bash
npx shadcn@latest init
```

Конфигурация: TypeScript, default style, CSS variables, alias `@/components`.

- [ ] **Шаг 5:** Установить тестовые зависимости:

```bash
npm install -D vitest @testing-library/react @testing-library/jest-dom @testing-library/user-event jsdom @vitest/coverage-v8
npm install -D @playwright/test
npx playwright install
```

- [ ] **Шаг 6:** Настроить Vitest в `vite.config.ts` (добавить секцию test):

```typescript
/// <reference types="vitest/config" />
// ... добавить в defineConfig:
test: {
  globals: true,
  environment: "jsdom",
  setupFiles: ["./tests/setup.ts"],
  css: true,
},
```

- [ ] **Шаг 7:** Создать `frontend/tests/setup.ts`:

```typescript
import "@testing-library/jest-dom/vitest";
```

- [ ] **Шаг 8:** Коммит: `init(frontend): react + vite + tailwind + shadcn/ui`

---

## Task 2: Backend — конфигурация и утилиты

### Task 2.1: Конфигурация приложения

**Файлы:**
- Создать: `backend/app/config.py`
- Тесты: `backend/tests/test_config.py`

- [ ] **Шаг 1:** Написать тест `backend/tests/test_config.py`:

```python
from app.config import Settings

def test_default_settings():
    settings = Settings()
    assert settings.backend_host == "127.0.0.1"
    assert settings.backend_port == 8000
    assert settings.max_file_size_mb == 20
    assert settings.default_model == "birefnet-general"

def test_max_file_size_bytes():
    settings = Settings()
    assert settings.max_file_size_bytes == 20 * 1024 * 1024

def test_custom_settings(monkeypatch):
    monkeypatch.setenv("MAX_FILE_SIZE_MB", "50")
    monkeypatch.setenv("DEFAULT_MODEL", "u2net")
    settings = Settings()
    assert settings.max_file_size_mb == 50
    assert settings.default_model == "u2net"
```

- [ ] **Шаг 2:** Запустить тест, убедиться что FAIL
- [ ] **Шаг 3:** Реализовать `backend/app/config.py`:

```python
from functools import lru_cache
from pydantic_settings import BaseSettings

class Settings(BaseSettings):
    backend_host: str = "127.0.0.1"
    backend_port: int = 8000
    allowed_origins: str = "http://localhost:5173"
    max_file_size_mb: int = 20
    default_model: str = "birefnet-general"
    log_level: str = "info"

    @property
    def max_file_size_bytes(self) -> int:
        return self.max_file_size_mb * 1024 * 1024

    @property
    def allowed_origins_list(self) -> list[str]:
        return [origin.strip() for origin in self.allowed_origins.split(",")]

    model_config = {"env_file": ".env", "env_file_encoding": "utf-8"}

@lru_cache
def get_settings() -> Settings:
    return Settings()
```

- [ ] **Шаг 4:** Запустить тест, убедиться что PASS
- [ ] **Шаг 5:** Коммит: `feat(backend): application configuration via env vars`

---

### Task 2.2: Константы и валидация

**Файлы:**
- Создать: `backend/app/utils/constants.py`
- Создать: `backend/app/utils/validators.py`
- Тесты: `backend/tests/test_utils/test_validators.py`

- [ ] **Шаг 1:** Создать `backend/app/utils/constants.py`:

```python
SUPPORTED_IMAGE_FORMATS = {"image/jpeg", "image/png", "image/webp", "image/bmp", "image/tiff"}
SUPPORTED_EXTENSIONS = {".jpg", ".jpeg", ".png", ".webp", ".bmp", ".tiff", ".tif"}

AVAILABLE_MODELS = {
    "birefnet-general": "BiRefNet General (лучшее качество)",
    "birefnet-portrait": "BiRefNet Portrait (портреты)",
    "isnet-general-use": "IS-Net General (быстрое, хорошее)",
    "u2net": "U2-Net (классическое)",
    "u2net_human_seg": "U2-Net Human (сегментация людей)",
    "bria-rmbg": "BRIA RMBG (коммерческие фото)",
    "silueta": "Silueta (самое быстрое)",
}

DEFAULT_MODEL_ID = "birefnet-general"

OUTPUT_FORMATS = {"png", "webp"}

MAX_IMAGE_DIMENSION = 4096
MIN_IMAGE_DIMENSION = 10
```

- [ ] **Шаг 2:** Написать тест `backend/tests/test_utils/test_validators.py`:

```python
import io
from PIL import Image
import pytest
from app.utils.validators import validate_image_file, validate_model_id, ValidationError

def create_test_image(width=100, height=100, fmt="PNG") -> bytes:
    img = Image.new("RGB", (width, height), color="red")
    buf = io.BytesIO()
    img.save(buf, format=fmt)
    return buf.getvalue()

def test_validate_valid_png():
    data = create_test_image(fmt="PNG")
    result = validate_image_file(data, "test.png", "image/png", max_size=1024 * 1024)
    assert result is True

def test_validate_rejects_oversized_file():
    data = create_test_image(width=100, height=100)
    with pytest.raises(ValidationError, match="размер"):
        validate_image_file(data, "test.png", "image/png", max_size=10)

def test_validate_rejects_unsupported_format():
    with pytest.raises(ValidationError, match="формат"):
        validate_image_file(b"fake", "test.svg", "image/svg+xml", max_size=1024 * 1024)

def test_validate_rejects_too_large_dimensions():
    data = create_test_image(width=5000, height=5000)
    with pytest.raises(ValidationError, match="размер"):
        validate_image_file(data, "test.png", "image/png", max_size=50 * 1024 * 1024)

def test_validate_model_id_valid():
    assert validate_model_id("birefnet-general") is True

def test_validate_model_id_invalid():
    with pytest.raises(ValidationError, match="модель"):
        validate_model_id("nonexistent-model")
```

- [ ] **Шаг 3:** Запустить тест — FAIL
- [ ] **Шаг 4:** Реализовать `backend/app/utils/validators.py`:

```python
import io
from PIL import Image
from app.utils.constants import (
    SUPPORTED_IMAGE_FORMATS,
    SUPPORTED_EXTENSIONS,
    AVAILABLE_MODELS,
    MAX_IMAGE_DIMENSION,
    MIN_IMAGE_DIMENSION,
)

class ValidationError(Exception):
    def __init__(self, message: str, code: str = "validation_error"):
        self.message = message
        self.code = code
        super().__init__(self.message)

def validate_image_file(
    data: bytes, filename: str, content_type: str, max_size: int
) -> bool:
    ext = "." + filename.rsplit(".", 1)[-1].lower() if "." in filename else ""

    if content_type not in SUPPORTED_IMAGE_FORMATS and ext not in SUPPORTED_EXTENSIONS:
        raise ValidationError(
            f"Неподдерживаемый формат файла. Допустимые: {', '.join(SUPPORTED_EXTENSIONS)}",
            code="unsupported_format",
        )

    if len(data) > max_size:
        raise ValidationError(
            f"Файл слишком большой. Максимальный размер: {max_size // (1024 * 1024)} МБ",
            code="file_too_large",
        )

    try:
        img = Image.open(io.BytesIO(data))
        width, height = img.size
    except Exception:
        raise ValidationError("Не удалось прочитать изображение", code="invalid_image")

    if width > MAX_IMAGE_DIMENSION or height > MAX_IMAGE_DIMENSION:
        raise ValidationError(
            f"Изображение слишком большое. Максимальный размер: {MAX_IMAGE_DIMENSION}x{MAX_IMAGE_DIMENSION}px",
            code="dimensions_too_large",
        )

    if width < MIN_IMAGE_DIMENSION or height < MIN_IMAGE_DIMENSION:
        raise ValidationError(
            f"Изображение слишком маленькое. Минимальный размер: {MIN_IMAGE_DIMENSION}x{MIN_IMAGE_DIMENSION}px",
            code="dimensions_too_small",
        )

    return True

def validate_model_id(model_id: str) -> bool:
    if model_id not in AVAILABLE_MODELS:
        raise ValidationError(
            f"Неизвестная модель: {model_id}. Доступные: {', '.join(AVAILABLE_MODELS.keys())}",
            code="unknown_model",
        )
    return True
```

- [ ] **Шаг 5:** Запустить тест — PASS
- [ ] **Шаг 6:** Коммит: `feat(backend): constants and file validation`

---

## Task 3: Backend — сервисный слой ML

### Task 3.1: Model Manager — управление моделями

**Файлы:**
- Создать: `backend/app/services/model_manager.py`
- Тесты: `backend/tests/test_services/test_model_manager.py`

- [ ] **Шаг 1:** Написать тест `backend/tests/test_services/test_model_manager.py`:

```python
import pytest
from unittest.mock import patch, MagicMock
from app.services.model_manager import ModelManager

def test_get_available_models():
    manager = ModelManager()
    models = manager.get_available_models()
    assert "birefnet-general" in models
    assert isinstance(models["birefnet-general"], str)

def test_get_default_model():
    manager = ModelManager(default_model="birefnet-general")
    assert manager.default_model == "birefnet-general"

def test_create_session_caches():
    manager = ModelManager()
    with patch("app.services.model_manager.new_session") as mock_new:
        mock_session = MagicMock()
        mock_new.return_value = mock_session
        s1 = manager.get_session("u2net")
        s2 = manager.get_session("u2net")
        assert s1 is s2
        mock_new.assert_called_once()

def test_invalid_model_raises():
    manager = ModelManager()
    with pytest.raises(ValueError, match="модель"):
        manager.get_session("nonexistent")
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `backend/app/services/model_manager.py`:

```python
import logging
from threading import Lock
from rembg.sessions import new_session
from rembg.sessions.base import BaseSession
from app.utils.constants import AVAILABLE_MODELS, DEFAULT_MODEL_ID

logger = logging.getLogger(__name__)

class ModelManager:
    def __init__(self, default_model: str = DEFAULT_MODEL_ID):
        self._sessions: dict[str, BaseSession] = {}
        self._lock = Lock()
        self.default_model = default_model

    def get_session(self, model_id: str) -> BaseSession:
        if model_id not in AVAILABLE_MODELS:
            raise ValueError(
                f"Неизвестная модель: {model_id}. "
                f"Доступные: {', '.join(AVAILABLE_MODELS.keys())}"
            )

        with self._lock:
            if model_id not in self._sessions:
                logger.info("Загрузка модели: %s", model_id)
                self._sessions[model_id] = new_session(model_id)
                logger.info("Модель загружена: %s", model_id)
            return self._sessions[model_id]

    def get_available_models(self) -> dict[str, str]:
        return AVAILABLE_MODELS.copy()

    def preload_default(self) -> None:
        self.get_session(self.default_model)
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(backend): model manager with session caching`

---

### Task 3.2: Image Processor — пре/пост-обработка

**Файлы:**
- Создать: `backend/app/services/image_processor.py`
- Тесты: `backend/tests/test_services/test_image_processor.py`

- [ ] **Шаг 1:** Написать тест:

```python
import io
import pytest
from PIL import Image
from app.services.image_processor import ImageProcessor

def create_test_image(width=200, height=200, mode="RGB") -> bytes:
    img = Image.new(mode, (width, height), color="red")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def test_load_image_from_bytes():
    data = create_test_image()
    img = ImageProcessor.load_from_bytes(data)
    assert img.size == (200, 200)

def test_load_invalid_bytes_raises():
    with pytest.raises(ValueError):
        ImageProcessor.load_from_bytes(b"not an image")

def test_convert_to_png():
    img = Image.new("RGBA", (50, 50), (255, 0, 0, 128))
    result = ImageProcessor.to_bytes(img, "png")
    loaded = Image.open(io.BytesIO(result))
    assert loaded.format == "PNG"

def test_convert_to_webp():
    img = Image.new("RGBA", (50, 50), (255, 0, 0, 128))
    result = ImageProcessor.to_bytes(img, "webp")
    loaded = Image.open(io.BytesIO(result))
    assert loaded.format == "WEBP"

def test_resize_large_image():
    img = Image.new("RGB", (5000, 3000))
    resized = ImageProcessor.fit_to_max_dimension(img, max_dim=2048)
    assert max(resized.size) <= 2048
    assert resized.size[0] / resized.size[1] == pytest.approx(5000 / 3000, rel=0.01)

def test_no_resize_small_image():
    img = Image.new("RGB", (500, 300))
    result = ImageProcessor.fit_to_max_dimension(img, max_dim=2048)
    assert result.size == (500, 300)

def test_ensure_rgb():
    gray = Image.new("L", (50, 50))
    rgb = ImageProcessor.ensure_rgb(gray)
    assert rgb.mode == "RGB"

def test_ensure_rgb_keeps_rgb():
    img = Image.new("RGB", (50, 50))
    result = ImageProcessor.ensure_rgb(img)
    assert result.mode == "RGB"
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `backend/app/services/image_processor.py`:

```python
import io
from PIL import Image

class ImageProcessor:
    @staticmethod
    def load_from_bytes(data: bytes) -> Image.Image:
        try:
            img = Image.open(io.BytesIO(data))
            img.load()
            return img
        except Exception as e:
            raise ValueError(f"Не удалось загрузить изображение: {e}")

    @staticmethod
    def to_bytes(img: Image.Image, output_format: str = "png") -> bytes:
        buf = io.BytesIO()
        fmt = output_format.upper()
        if fmt == "WEBP":
            img.save(buf, format="WEBP", quality=95, lossless=False)
        else:
            img.save(buf, format="PNG", optimize=True)
        return buf.getvalue()

    @staticmethod
    def fit_to_max_dimension(img: Image.Image, max_dim: int = 2048) -> Image.Image:
        width, height = img.size
        if width <= max_dim and height <= max_dim:
            return img

        scale = max_dim / max(width, height)
        new_width = int(width * scale)
        new_height = int(height * scale)
        return img.resize((new_width, new_height), Image.Resampling.LANCZOS)

    @staticmethod
    def ensure_rgb(img: Image.Image) -> Image.Image:
        if img.mode == "RGB":
            return img
        if img.mode == "RGBA":
            return img
        return img.convert("RGB")
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(backend): image pre/post-processing`

---

### Task 3.3: Background Remover Service — ядро

**Файлы:**
- Создать: `backend/app/services/background_remover.py`
- Тесты: `backend/tests/test_services/test_background_remover.py`

- [ ] **Шаг 1:** Написать тест:

```python
import io
import pytest
from unittest.mock import patch, MagicMock
from PIL import Image
from app.services.background_remover import BackgroundRemoverService

def create_test_image(width=100, height=100) -> bytes:
    img = Image.new("RGB", (width, height), color="blue")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

def test_remove_background_returns_rgba():
    service = BackgroundRemoverService.__new__(BackgroundRemoverService)
    input_img = Image.new("RGB", (100, 100), "red")
    result_img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))

    with patch("app.services.background_remover.remove", return_value=result_img):
        mock_manager = MagicMock()
        mock_manager.get_session.return_value = MagicMock()
        service._model_manager = mock_manager
        service._processor = MagicMock()
        service._processor.load_from_bytes.return_value = input_img
        service._processor.to_bytes.return_value = b"png_bytes"

        result = service.process(create_test_image(), "birefnet-general", "png")
        assert result == b"png_bytes"

def test_process_with_invalid_data_raises():
    service = BackgroundRemoverService.__new__(BackgroundRemoverService)
    service._processor = MagicMock()
    service._processor.load_from_bytes.side_effect = ValueError("bad image")
    service._model_manager = MagicMock()

    with pytest.raises(ValueError, match="bad image"):
        service.process(b"invalid", "birefnet-general", "png")
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `backend/app/services/background_remover.py`:

```python
import logging
import time
from PIL import Image
from rembg import remove
from app.services.model_manager import ModelManager
from app.services.image_processor import ImageProcessor

logger = logging.getLogger(__name__)

class BackgroundRemoverService:
    def __init__(self, model_manager: ModelManager):
        self._model_manager = model_manager
        self._processor = ImageProcessor()

    def process(
        self,
        image_data: bytes,
        model_id: str,
        output_format: str = "png",
    ) -> bytes:
        start = time.monotonic()

        input_image = self._processor.load_from_bytes(image_data)
        input_image = self._processor.ensure_rgb(input_image)

        session = self._model_manager.get_session(model_id)

        result_image: Image.Image = remove(
            input_image,
            session=session,
            post_process_mask=True,
        )

        output_bytes = self._processor.to_bytes(result_image, output_format)

        elapsed = time.monotonic() - start
        logger.info(
            "Обработка завершена: модель=%s, размер=%dx%d, время=%.2fс",
            model_id,
            input_image.size[0],
            input_image.size[1],
            elapsed,
        )

        return output_bytes
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(backend): background removal service core`

---

## Task 4: Backend — API слой

### Task 4.1: Pydantic-схемы

**Файлы:**
- Создать: `backend/app/schemas/api_models.py`

- [ ] **Шаг 1:** Создать `backend/app/schemas/api_models.py`:

```python
from pydantic import BaseModel

class HealthResponse(BaseModel):
    status: str
    version: str

class ModelInfo(BaseModel):
    id: str
    name: str

class ModelsListResponse(BaseModel):
    models: list[ModelInfo]
    default_model: str

class ErrorResponse(BaseModel):
    error: str
    code: str
    detail: str | None = None

class ProcessingResponse(BaseModel):
    model_used: str
    output_format: str
    original_size: list[int]
    processing_time_ms: int
```

- [ ] **Шаг 2:** Коммит: `feat(backend): api pydantic schemas`

---

### Task 4.2: Health check эндпоинт

**Файлы:**
- Создать: `backend/app/api/health.py`
- Тесты: `backend/tests/test_api/test_health.py`

- [ ] **Шаг 1:** Написать тест:

```python
import pytest
from httpx import AsyncClient, ASGITransport
from app.main import create_app

@pytest.fixture
def app():
    return create_app()

@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

@pytest.mark.asyncio
async def test_health_returns_ok(client):
    response = await client.get("/api/health")
    assert response.status_code == 200
    data = response.json()
    assert data["status"] == "ok"
    assert "version" in data

@pytest.mark.asyncio
async def test_health_returns_json(client):
    response = await client.get("/api/health")
    assert response.headers["content-type"] == "application/json"
```

- [ ] **Шаг 2:** Запустить — FAIL (main.py ещё не существует)
- [ ] **Шаг 3:** Реализовать `backend/app/api/health.py`:

```python
from fastapi import APIRouter
from app.schemas.api_models import HealthResponse

router = APIRouter(tags=["health"])

VERSION = "1.0.0"

@router.get("/health", response_model=HealthResponse)
async def health_check():
    return HealthResponse(status="ok", version=VERSION)
```

- [ ] **Шаг 4:** Реализовать минимальный `backend/app/main.py` (полная версия в Task 4.4):

```python
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware
from app.config import get_settings
from app.api.health import router as health_router

logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("Запуск приложения, модель по умолчанию: %s", settings.default_model)
    yield
    logger.info("Остановка приложения")

def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Background Remover API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    app.include_router(health_router, prefix="/api")

    return app
```

- [ ] **Шаг 5:** Запустить тесты — PASS
- [ ] **Шаг 6:** Коммит: `feat(backend): health check endpoint`

---

### Task 4.3: Эндпоинт удаления фона

**Файлы:**
- Создать: `backend/app/api/remove_bg.py`
- Тесты: `backend/tests/test_api/test_remove_bg.py`

- [ ] **Шаг 1:** Написать тесты `backend/tests/test_api/test_remove_bg.py`:

```python
import io
import pytest
from unittest.mock import patch, MagicMock
from httpx import AsyncClient, ASGITransport
from PIL import Image
from app.main import create_app

def create_test_png(width=100, height=100) -> bytes:
    img = Image.new("RGB", (width, height), "green")
    buf = io.BytesIO()
    img.save(buf, format="PNG")
    return buf.getvalue()

@pytest.fixture
def app():
    return create_app()

@pytest.fixture
async def client(app):
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as c:
        yield c

@pytest.mark.asyncio
async def test_remove_bg_success(client):
    result_img = Image.new("RGBA", (100, 100), (0, 0, 0, 0))
    result_buf = io.BytesIO()
    result_img.save(result_buf, format="PNG")

    with patch("app.api.remove_bg.get_bg_service") as mock_get:
        mock_service = MagicMock()
        mock_service.process.return_value = result_buf.getvalue()
        mock_get.return_value = mock_service

        png_data = create_test_png()
        response = await client.post(
            "/api/remove-background",
            files={"file": ("test.png", png_data, "image/png")},
            data={"model": "birefnet-general", "output_format": "png"},
        )
        assert response.status_code == 200
        assert response.headers["content-type"] == "image/png"

@pytest.mark.asyncio
async def test_remove_bg_no_file(client):
    response = await client.post("/api/remove-background")
    assert response.status_code == 422

@pytest.mark.asyncio
async def test_remove_bg_invalid_format(client):
    response = await client.post(
        "/api/remove-background",
        files={"file": ("test.txt", b"not an image", "text/plain")},
    )
    assert response.status_code == 400

@pytest.mark.asyncio
async def test_get_models(client):
    response = await client.get("/api/models")
    assert response.status_code == 200
    data = response.json()
    assert "models" in data
    assert "default_model" in data
    assert len(data["models"]) > 0
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `backend/app/api/remove_bg.py`:

```python
import logging
import time
from fastapi import APIRouter, File, Form, UploadFile, HTTPException
from fastapi.responses import Response
from app.config import get_settings
from app.services.background_remover import BackgroundRemoverService
from app.services.model_manager import ModelManager
from app.schemas.api_models import ModelsListResponse, ModelInfo
from app.utils.validators import validate_image_file, validate_model_id, ValidationError
from app.utils.constants import AVAILABLE_MODELS, OUTPUT_FORMATS

logger = logging.getLogger(__name__)
router = APIRouter(tags=["background-removal"])

_service: BackgroundRemoverService | None = None

def get_bg_service() -> BackgroundRemoverService:
    global _service
    if _service is None:
        settings = get_settings()
        manager = ModelManager(default_model=settings.default_model)
        _service = BackgroundRemoverService(manager)
    return _service

CONTENT_TYPES = {"png": "image/png", "webp": "image/webp"}

@router.post("/remove-background")
async def remove_background(
    file: UploadFile = File(...),
    model: str = Form(None),
    output_format: str = Form("png"),
):
    settings = get_settings()
    model_id = model or settings.default_model

    if output_format not in OUTPUT_FORMATS:
        raise HTTPException(status_code=400, detail=f"Формат {output_format} не поддерживается")

    image_data = await file.read()

    try:
        validate_image_file(
            image_data, file.filename or "", file.content_type or "", settings.max_file_size_bytes
        )
        validate_model_id(model_id)
    except ValidationError as e:
        raise HTTPException(status_code=400, detail=e.message)

    try:
        result_bytes = get_bg_service().process(image_data, model_id, output_format)
    except Exception as e:
        logger.exception("Ошибка при обработке изображения")
        raise HTTPException(status_code=500, detail="Ошибка при обработке изображения")

    return Response(
        content=result_bytes,
        media_type=CONTENT_TYPES.get(output_format, "image/png"),
        headers={"Content-Disposition": f'attachment; filename="result.{output_format}"'},
    )

@router.get("/models", response_model=ModelsListResponse)
async def list_models():
    settings = get_settings()
    models = [ModelInfo(id=k, name=v) for k, v in AVAILABLE_MODELS.items()]
    return ModelsListResponse(models=models, default_model=settings.default_model)
```

- [ ] **Шаг 4:** Запустить тесты — PASS
- [ ] **Шаг 5:** Коммит: `feat(backend): background removal and models endpoints`

---

### Task 4.4: Сборка main.py и роутер

**Файлы:**
- Модифицировать: `backend/app/main.py`
- Создать: `backend/app/api/router.py`

- [ ] **Шаг 1:** Создать `backend/app/api/router.py`:

```python
from fastapi import APIRouter
from app.api.health import router as health_router
from app.api.remove_bg import router as remove_bg_router

api_router = APIRouter(prefix="/api")
api_router.include_router(health_router)
api_router.include_router(remove_bg_router)
```

- [ ] **Шаг 2:** Обновить `backend/app/main.py` — использовать `api_router`, добавить exception handler для `ValidationError`, добавить предзагрузку модели в `lifespan`:

```python
import logging
from contextlib import asynccontextmanager
from fastapi import FastAPI, Request
from fastapi.middleware.cors import CORSMiddleware
from fastapi.responses import JSONResponse
from app.config import get_settings
from app.api.router import api_router
from app.api.remove_bg import get_bg_service
from app.utils.validators import ValidationError

logging.basicConfig(level=logging.INFO, format="%(asctime)s [%(levelname)s] %(name)s: %(message)s")
logger = logging.getLogger(__name__)

@asynccontextmanager
async def lifespan(app: FastAPI):
    settings = get_settings()
    logger.info("Предзагрузка модели: %s", settings.default_model)
    get_bg_service()._model_manager.preload_default()
    logger.info("Модель готова")
    yield
    logger.info("Остановка приложения")

def create_app() -> FastAPI:
    settings = get_settings()

    app = FastAPI(
        title="Background Remover API",
        version="1.0.0",
        lifespan=lifespan,
    )

    app.add_middleware(
        CORSMiddleware,
        allow_origins=settings.allowed_origins_list,
        allow_credentials=True,
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @app.exception_handler(ValidationError)
    async def validation_error_handler(request: Request, exc: ValidationError):
        return JSONResponse(status_code=400, content={"error": exc.message, "code": exc.code})

    app.include_router(api_router)

    return app

app = create_app()
```

- [ ] **Шаг 3:** Проверить запуск: `uvicorn app.main:app --reload` из `backend/`
- [ ] **Шаг 4:** Запустить все тесты бэкенда: `pytest --tb=short -q`
- [ ] **Шаг 5:** Коммит: `feat(backend): complete api assembly with lifespan`

---

## Task 5: Frontend — типы, утилиты, API-клиент

### Task 5.1: TypeScript-типы

**Файлы:**
- Создать: `frontend/src/types/index.ts`

- [ ] **Шаг 1:** Создать `frontend/src/types/index.ts`:

```typescript
export interface ModelInfo {
  id: string;
  name: string;
}

export interface ModelsResponse {
  models: ModelInfo[];
  default_model: string;
}

export interface ProcessingState {
  status: "idle" | "uploading" | "processing" | "done" | "error";
  progress: number;
  error: string | null;
}

export interface ImageFile {
  file: File;
  preview: string;
  width: number;
  height: number;
}

export interface ProcessedResult {
  blob: Blob;
  url: string;
  format: string;
}

export type OutputFormat = "png" | "webp";
```

- [ ] **Шаг 2:** Коммит: `feat(frontend): typescript type definitions`

---

### Task 5.2: Константы и утилиты

**Файлы:**
- Создать: `frontend/src/lib/constants.ts`
- Создать: `frontend/src/lib/utils.ts`

- [ ] **Шаг 1:** Создать `frontend/src/lib/constants.ts`:

```typescript
export const API_BASE_URL = import.meta.env.VITE_API_URL || "/api";

export const ACCEPTED_IMAGE_TYPES: Record<string, string[]> = {
  "image/png": [".png"],
  "image/jpeg": [".jpg", ".jpeg"],
  "image/webp": [".webp"],
  "image/bmp": [".bmp"],
  "image/tiff": [".tiff", ".tif"],
};

export const MAX_FILE_SIZE_MB = 20;
export const MAX_FILE_SIZE_BYTES = MAX_FILE_SIZE_MB * 1024 * 1024;
```

- [ ] **Шаг 2:** Создать `frontend/src/lib/utils.ts`:

```typescript
import { type ClassValue, clsx } from "clsx";
import { twMerge } from "tailwind-merge";

export function cn(...inputs: ClassValue[]) {
  return twMerge(clsx(inputs));
}

export function formatFileSize(bytes: number): string {
  if (bytes < 1024) return `${bytes} B`;
  if (bytes < 1024 * 1024) return `${(bytes / 1024).toFixed(1)} KB`;
  return `${(bytes / (1024 * 1024)).toFixed(1)} MB`;
}

export function getImageDimensions(file: File): Promise<{ width: number; height: number }> {
  return new Promise((resolve, reject) => {
    const img = new window.Image();
    img.onload = () => {
      resolve({ width: img.naturalWidth, height: img.naturalHeight });
      URL.revokeObjectURL(img.src);
    };
    img.onerror = () => {
      URL.revokeObjectURL(img.src);
      reject(new Error("Failed to load image"));
    };
    img.src = URL.createObjectURL(file);
  });
}
```

- [ ] **Шаг 3:** Коммит: `feat(frontend): constants and utility functions`

---

### Task 5.3: API-клиент

**Файлы:**
- Создать: `frontend/src/services/api-client.ts`
- Тесты: `frontend/tests/services/api-client.test.ts`

- [ ] **Шаг 1:** Написать тест `frontend/tests/services/api-client.test.ts`:

```typescript
import { describe, it, expect, vi, beforeEach } from "vitest";
import { apiClient } from "@/services/api-client";

describe("apiClient", () => {
  beforeEach(() => {
    vi.restoreAllMocks();
  });

  it("fetchModels returns models list", async () => {
    const mockResponse = {
      models: [{ id: "birefnet-general", name: "BiRefNet General" }],
      default_model: "birefnet-general",
    };

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      json: () => Promise.resolve(mockResponse),
    });

    const result = await apiClient.fetchModels();
    expect(result.models).toHaveLength(1);
    expect(result.default_model).toBe("birefnet-general");
  });

  it("removeBackground sends file and returns blob", async () => {
    const mockBlob = new Blob(["fake-image"], { type: "image/png" });

    global.fetch = vi.fn().mockResolvedValue({
      ok: true,
      blob: () => Promise.resolve(mockBlob),
    });

    const file = new File(["test"], "test.png", { type: "image/png" });
    const result = await apiClient.removeBackground(file, "birefnet-general", "png");
    expect(result).toBeInstanceOf(Blob);
  });

  it("removeBackground throws on error response", async () => {
    global.fetch = vi.fn().mockResolvedValue({
      ok: false,
      status: 400,
      json: () => Promise.resolve({ error: "Invalid file" }),
    });

    const file = new File(["test"], "test.png", { type: "image/png" });
    await expect(
      apiClient.removeBackground(file, "birefnet-general", "png")
    ).rejects.toThrow();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/services/api-client.ts`:

```typescript
import { API_BASE_URL } from "@/lib/constants";
import type { ModelsResponse, OutputFormat } from "@/types";

class ApiClient {
  private baseUrl: string;

  constructor(baseUrl: string = API_BASE_URL) {
    this.baseUrl = baseUrl;
  }

  async fetchModels(): Promise<ModelsResponse> {
    const response = await fetch(`${this.baseUrl}/models`);
    if (!response.ok) {
      throw new Error(`Ошибка загрузки моделей: ${response.status}`);
    }
    return response.json();
  }

  async removeBackground(
    file: File,
    model: string,
    outputFormat: OutputFormat
  ): Promise<Blob> {
    const formData = new FormData();
    formData.append("file", file);
    formData.append("model", model);
    formData.append("output_format", outputFormat);

    const response = await fetch(`${this.baseUrl}/remove-background`, {
      method: "POST",
      body: formData,
    });

    if (!response.ok) {
      const error = await response.json().catch(() => ({ error: "Неизвестная ошибка" }));
      throw new Error(error.error || error.detail || `Ошибка: ${response.status}`);
    }

    return response.blob();
  }

  async checkHealth(): Promise<boolean> {
    try {
      const response = await fetch(`${this.baseUrl}/health`);
      return response.ok;
    } catch {
      return false;
    }
  }
}

export const apiClient = new ApiClient();
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): api client for backend communication`

---

## Task 6: Frontend — хуки

### Task 6.1: useFileUpload

**Файлы:**
- Создать: `frontend/src/hooks/use-file-upload.ts`
- Тесты: `frontend/tests/hooks/use-file-upload.test.ts`

- [ ] **Шаг 1:** Написать тест:

```typescript
import { describe, it, expect } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useFileUpload } from "@/hooks/use-file-upload";

describe("useFileUpload", () => {
  it("starts with null image", () => {
    const { result } = renderHook(() => useFileUpload());
    expect(result.current.imageFile).toBeNull();
  });

  it("validates file type", async () => {
    const { result } = renderHook(() => useFileUpload());
    const invalidFile = new File(["test"], "test.txt", { type: "text/plain" });

    await act(async () => {
      result.current.handleFile(invalidFile);
    });

    expect(result.current.error).toBeTruthy();
    expect(result.current.imageFile).toBeNull();
  });

  it("validates file size", async () => {
    const { result } = renderHook(() => useFileUpload());
    const bigContent = new Uint8Array(25 * 1024 * 1024);
    const bigFile = new File([bigContent], "big.png", { type: "image/png" });

    await act(async () => {
      result.current.handleFile(bigFile);
    });

    expect(result.current.error).toBeTruthy();
  });

  it("clears state on reset", async () => {
    const { result } = renderHook(() => useFileUpload());

    await act(async () => {
      result.current.reset();
    });

    expect(result.current.imageFile).toBeNull();
    expect(result.current.error).toBeNull();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/hooks/use-file-upload.ts`:

```typescript
import { useState, useCallback } from "react";
import type { ImageFile } from "@/types";
import { ACCEPTED_IMAGE_TYPES, MAX_FILE_SIZE_BYTES, MAX_FILE_SIZE_MB } from "@/lib/constants";
import { getImageDimensions } from "@/lib/utils";

const ACCEPTED_MIME_TYPES = new Set(Object.keys(ACCEPTED_IMAGE_TYPES));

export function useFileUpload() {
  const [imageFile, setImageFile] = useState<ImageFile | null>(null);
  const [error, setError] = useState<string | null>(null);

  const handleFile = useCallback(async (file: File) => {
    setError(null);

    if (!ACCEPTED_MIME_TYPES.has(file.type)) {
      setError("Неподдерживаемый формат. Используйте PNG, JPEG, WebP, BMP или TIFF.");
      return;
    }

    if (file.size > MAX_FILE_SIZE_BYTES) {
      setError(`Файл слишком большой. Максимум: ${MAX_FILE_SIZE_MB} МБ.`);
      return;
    }

    try {
      const { width, height } = await getImageDimensions(file);
      const preview = URL.createObjectURL(file);
      setImageFile({ file, preview, width, height });
    } catch {
      setError("Не удалось прочитать изображение.");
    }
  }, []);

  const reset = useCallback(() => {
    if (imageFile?.preview) {
      URL.revokeObjectURL(imageFile.preview);
    }
    setImageFile(null);
    setError(null);
  }, [imageFile]);

  return { imageFile, error, handleFile, reset };
}
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): file upload hook with validation`

---

### Task 6.2: useBackgroundRemoval

**Файлы:**
- Создать: `frontend/src/hooks/use-background-removal.ts`
- Тесты: `frontend/tests/hooks/use-background-removal.test.ts`

- [ ] **Шаг 1:** Написать тест:

```typescript
import { describe, it, expect, vi } from "vitest";
import { renderHook, act } from "@testing-library/react";
import { useBackgroundRemoval } from "@/hooks/use-background-removal";

vi.mock("@/services/api-client", () => ({
  apiClient: {
    removeBackground: vi.fn(),
    fetchModels: vi.fn().mockResolvedValue({
      models: [{ id: "birefnet-general", name: "BiRefNet General" }],
      default_model: "birefnet-general",
    }),
  },
}));

describe("useBackgroundRemoval", () => {
  it("starts in idle state", () => {
    const { result } = renderHook(() => useBackgroundRemoval());
    expect(result.current.state.status).toBe("idle");
    expect(result.current.result).toBeNull();
  });

  it("sets error on processing failure", async () => {
    const { apiClient } = await import("@/services/api-client");
    vi.mocked(apiClient.removeBackground).mockRejectedValue(new Error("Server error"));

    const { result } = renderHook(() => useBackgroundRemoval());
    const file = new File(["test"], "test.png", { type: "image/png" });

    await act(async () => {
      await result.current.processImage(file);
    });

    expect(result.current.state.status).toBe("error");
    expect(result.current.state.error).toBeTruthy();
  });

  it("clears result on reset", async () => {
    const { result } = renderHook(() => useBackgroundRemoval());

    act(() => {
      result.current.reset();
    });

    expect(result.current.state.status).toBe("idle");
    expect(result.current.result).toBeNull();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/hooks/use-background-removal.ts`:

```typescript
import { useState, useCallback, useEffect } from "react";
import { apiClient } from "@/services/api-client";
import type { ProcessingState, ProcessedResult, OutputFormat, ModelInfo } from "@/types";

export function useBackgroundRemoval() {
  const [state, setState] = useState<ProcessingState>({
    status: "idle",
    progress: 0,
    error: null,
  });
  const [result, setResult] = useState<ProcessedResult | null>(null);
  const [models, setModels] = useState<ModelInfo[]>([]);
  const [selectedModel, setSelectedModel] = useState("birefnet-general");
  const [outputFormat, setOutputFormat] = useState<OutputFormat>("png");

  useEffect(() => {
    apiClient.fetchModels().then((data) => {
      setModels(data.models);
      setSelectedModel(data.default_model);
    }).catch(() => {});
  }, []);

  const processImage = useCallback(
    async (file: File) => {
      setState({ status: "processing", progress: 0, error: null });

      if (result?.url) {
        URL.revokeObjectURL(result.url);
      }

      try {
        const blob = await apiClient.removeBackground(file, selectedModel, outputFormat);
        const url = URL.createObjectURL(blob);

        setResult({ blob, url, format: outputFormat });
        setState({ status: "done", progress: 100, error: null });
      } catch (err) {
        const message = err instanceof Error ? err.message : "Неизвестная ошибка";
        setState({ status: "error", progress: 0, error: message });
      }
    },
    [selectedModel, outputFormat, result]
  );

  const reset = useCallback(() => {
    if (result?.url) {
      URL.revokeObjectURL(result.url);
    }
    setResult(null);
    setState({ status: "idle", progress: 0, error: null });
  }, [result]);

  const downloadResult = useCallback(() => {
    if (!result) return;

    const link = document.createElement("a");
    link.href = result.url;
    link.download = `background-removed.${result.format}`;
    link.click();
  }, [result]);

  return {
    state,
    result,
    models,
    selectedModel,
    outputFormat,
    setSelectedModel,
    setOutputFormat,
    processImage,
    reset,
    downloadResult,
  };
}
```

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): background removal processing hook`

---

## Task 7: Frontend — UI компоненты

### Task 7.1: shadcn/ui базовые компоненты

**Файлы:**
- Создать: shadcn/ui компоненты через CLI

- [ ] **Шаг 1:** Установить необходимые shadcn/ui компоненты:

```bash
cd frontend
npx shadcn@latest add button
npx shadcn@latest add select
npx shadcn@latest add slider
npx shadcn@latest add tooltip
npx shadcn@latest add toast
npx shadcn@latest add sonner
```

- [ ] **Шаг 2:** Коммит: `feat(frontend): shadcn/ui base components`

---

### Task 7.2: DropZone — зона загрузки

**Файлы:**
- Создать: `frontend/src/components/drop-zone.tsx`
- Тесты: `frontend/tests/components/drop-zone.test.tsx`

- [ ] **Шаг 1:** Написать тест:

```typescript
import { describe, it, expect, vi } from "vitest";
import { render, screen, fireEvent } from "@testing-library/react";
import { DropZone } from "@/components/drop-zone";

describe("DropZone", () => {
  it("renders upload prompt", () => {
    render(<DropZone onFileAccepted={vi.fn()} />);
    expect(screen.getByText(/перетащите/i)).toBeInTheDocument();
  });

  it("shows disabled state", () => {
    render(<DropZone onFileAccepted={vi.fn()} disabled />);
    const zone = screen.getByRole("presentation");
    expect(zone).toHaveClass("opacity-50");
  });

  it("calls onFileAccepted with valid file", async () => {
    const onFile = vi.fn();
    render(<DropZone onFileAccepted={onFile} />);

    const input = screen.getByTestId("file-input");
    const file = new File(["test"], "test.png", { type: "image/png" });

    fireEvent.change(input, { target: { files: [file] } });
    expect(onFile).toHaveBeenCalledWith(file);
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/components/drop-zone.tsx`:

Компонент с:
- react-dropzone для drag & drop
- Визуальная зона с пунктирной рамкой
- Анимация при наведении файла (framer-motion)
- Иконка загрузки (lucide-react: Upload)
- Поддержка клика для выбора файла
- Поддержка вставки из буфера (Ctrl+V)
- Текст подсказки: "Перетащите изображение сюда или нажмите для выбора"
- Список поддерживаемых форматов
- `data-testid="file-input"` на скрытом input

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): drag-and-drop upload zone component`

---

### Task 7.3: ImagePreview — сравнение до/после

**Файлы:**
- Создать: `frontend/src/components/image-preview.tsx`
- Создать: `frontend/src/hooks/use-image-comparison.ts`
- Тесты: `frontend/tests/components/image-preview.test.tsx`

- [ ] **Шаг 1:** Написать тест:

```typescript
import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ImagePreview } from "@/components/image-preview";

describe("ImagePreview", () => {
  it("shows original image", () => {
    render(
      <ImagePreview
        originalUrl="data:image/png;base64,test"
        resultUrl={null}
      />
    );
    const img = screen.getByAltText("Оригинал");
    expect(img).toBeInTheDocument();
  });

  it("shows both images when result available", () => {
    render(
      <ImagePreview
        originalUrl="data:image/png;base64,orig"
        resultUrl="data:image/png;base64,result"
      />
    );
    expect(screen.getByAltText("Оригинал")).toBeInTheDocument();
    expect(screen.getByAltText("Результат")).toBeInTheDocument();
  });

  it("shows comparison slider when result exists", () => {
    render(
      <ImagePreview
        originalUrl="data:image/png;base64,orig"
        resultUrl="data:image/png;base64,result"
      />
    );
    expect(screen.getByRole("slider")).toBeInTheDocument();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/hooks/use-image-comparison.ts`:

```typescript
import { useState, useCallback, useRef } from "react";

export function useImageComparison() {
  const [sliderPosition, setSliderPosition] = useState(50);
  const containerRef = useRef<HTMLDivElement>(null);
  const isDragging = useRef(false);

  const handleMove = useCallback((clientX: number) => {
    if (!containerRef.current || !isDragging.current) return;
    const rect = containerRef.current.getBoundingClientRect();
    const x = clientX - rect.left;
    const percentage = Math.max(0, Math.min(100, (x / rect.width) * 100));
    setSliderPosition(percentage);
  }, []);

  const handlePointerDown = useCallback(() => {
    isDragging.current = true;
  }, []);

  const handlePointerUp = useCallback(() => {
    isDragging.current = false;
  }, []);

  return {
    sliderPosition,
    setSliderPosition,
    containerRef,
    handleMove,
    handlePointerDown,
    handlePointerUp,
  };
}
```

- [ ] **Шаг 4:** Реализовать `frontend/src/components/image-preview.tsx`:

Компонент с:
- Контейнер с двумя слоями изображений (оригинал и результат)
- Слайдер сравнения — CSS clip-path по горизонтали
- Drag-взаимодействие для перемещения слайдера
- Шахматный фон за результатом (для визуализации прозрачности)
- Плавная анимация переходов
- aria-label и role="slider" для доступности

- [ ] **Шаг 5:** Запустить — PASS
- [ ] **Шаг 6:** Коммит: `feat(frontend): before/after image comparison with slider`

---

### Task 7.4: ModelSelector — выбор модели

**Файлы:**
- Создать: `frontend/src/components/model-selector.tsx`
- Тесты: `frontend/tests/components/model-selector.test.tsx`

- [ ] **Шаг 1:** Написать тест:

```typescript
import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { ModelSelector } from "@/components/model-selector";

const mockModels = [
  { id: "birefnet-general", name: "BiRefNet General" },
  { id: "u2net", name: "U2-Net" },
];

describe("ModelSelector", () => {
  it("renders with models", () => {
    render(
      <ModelSelector
        models={mockModels}
        selected="birefnet-general"
        onSelect={vi.fn()}
        disabled={false}
      />
    );
    expect(screen.getByRole("combobox")).toBeInTheDocument();
  });

  it("shows disabled state", () => {
    render(
      <ModelSelector
        models={mockModels}
        selected="birefnet-general"
        onSelect={vi.fn()}
        disabled
      />
    );
    expect(screen.getByRole("combobox")).toBeDisabled();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать `frontend/src/components/model-selector.tsx`:

Компонент с shadcn/ui Select:
- Список моделей с названиями
- Выделение текущей модели
- Disabled-состояние при обработке
- Компактный вид

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): model selector component`

---

### Task 7.5: ProcessingStatus и DownloadPanel

**Файлы:**
- Создать: `frontend/src/components/processing-status.tsx`
- Создать: `frontend/src/components/download-panel.tsx`
- Тесты: `frontend/tests/components/processing-status.test.tsx`
- Тесты: `frontend/tests/components/download-panel.test.tsx`

- [ ] **Шаг 1:** Написать тесты для обоих компонентов:

ProcessingStatus:
```typescript
import { describe, it, expect } from "vitest";
import { render, screen } from "@testing-library/react";
import { ProcessingStatus } from "@/components/processing-status";

describe("ProcessingStatus", () => {
  it("shows spinner when processing", () => {
    render(<ProcessingStatus status="processing" />);
    expect(screen.getByRole("status")).toBeInTheDocument();
  });

  it("shows nothing when idle", () => {
    const { container } = render(<ProcessingStatus status="idle" />);
    expect(container.firstChild).toBeNull();
  });
});
```

DownloadPanel:
```typescript
import { describe, it, expect, vi } from "vitest";
import { render, screen } from "@testing-library/react";
import userEvent from "@testing-library/user-event";
import { DownloadPanel } from "@/components/download-panel";

describe("DownloadPanel", () => {
  it("renders download button", () => {
    render(
      <DownloadPanel
        onDownload={vi.fn()}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    );
    expect(screen.getByText(/скачать/i)).toBeInTheDocument();
  });

  it("calls onDownload on click", async () => {
    const onDownload = vi.fn();
    render(
      <DownloadPanel
        onDownload={onDownload}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    );

    await userEvent.click(screen.getByText(/скачать/i));
    expect(onDownload).toHaveBeenCalled();
  });

  it("shows reset button", () => {
    render(
      <DownloadPanel
        onDownload={vi.fn()}
        onReset={vi.fn()}
        format="png"
        onFormatChange={vi.fn()}
      />
    );
    expect(screen.getByText(/новое/i)).toBeInTheDocument();
  });
});
```

- [ ] **Шаг 2:** Запустить — FAIL
- [ ] **Шаг 3:** Реализовать оба компонента:

**ProcessingStatus:** Спиннер с анимацией (framer-motion), текст "Удаляем фон...", прогресс-бар

**DownloadPanel:** 
- Кнопка "Скачать результат" (primary)
- Переключатель формата PNG/WebP
- Кнопка "Новое изображение" (secondary/ghost)
- Компактный layout

- [ ] **Шаг 4:** Запустить — PASS
- [ ] **Шаг 5:** Коммит: `feat(frontend): processing status and download panel`

---

### Task 7.6: ErrorDisplay и AppHeader

**Файлы:**
- Создать: `frontend/src/components/error-display.tsx`
- Создать: `frontend/src/components/app-header.tsx`

- [ ] **Шаг 1:** Реализовать `frontend/src/components/error-display.tsx`:

Компонент:
- Красный banner с иконкой ошибки (lucide-react: AlertCircle)
- Текст ошибки
- Кнопка "Повторить" / "Закрыть"
- Анимация появления (framer-motion: AnimatePresence)

- [ ] **Шаг 2:** Реализовать `frontend/src/components/app-header.tsx`:

Компонент:
- Название приложения "Background Remover"
- Минималистичный стиль
- Иконка (lucide-react: Scissors или ImageMinus)

- [ ] **Шаг 3:** Коммит: `feat(frontend): error display and app header`

---

## Task 8: Frontend — сборка приложения

### Task 8.1: App.tsx — главный компонент

**Файлы:**
- Модифицировать: `frontend/src/App.tsx`
- Модифицировать: `frontend/src/App.css`
- Модифицировать: `frontend/src/main.tsx`

- [ ] **Шаг 1:** Реализовать `frontend/src/App.tsx`:

```typescript
import { AppHeader } from "@/components/app-header";
import { DropZone } from "@/components/drop-zone";
import { ImagePreview } from "@/components/image-preview";
import { ModelSelector } from "@/components/model-selector";
import { ProcessingStatus } from "@/components/processing-status";
import { DownloadPanel } from "@/components/download-panel";
import { ErrorDisplay } from "@/components/error-display";
import { useFileUpload } from "@/hooks/use-file-upload";
import { useBackgroundRemoval } from "@/hooks/use-background-removal";

export default function App() {
  const upload = useFileUpload();
  const removal = useBackgroundRemoval();

  const handleFileAccepted = async (file: File) => {
    await upload.handleFile(file);
  };

  const handleProcess = async () => {
    if (!upload.imageFile) return;
    await removal.processImage(upload.imageFile.file);
  };

  const handleReset = () => {
    upload.reset();
    removal.reset();
  };

  const isProcessing = removal.state.status === "processing";
  const isDone = removal.state.status === "done";
  const hasError = removal.state.status === "error" || !!upload.error;

  return (
    <div className="min-h-screen bg-background flex flex-col">
      <AppHeader />

      <main className="flex-1 container mx-auto px-4 py-8 max-w-4xl">
        {!upload.imageFile ? (
          <DropZone onFileAccepted={handleFileAccepted} disabled={isProcessing} />
        ) : (
          <div className="space-y-6">
            <ImagePreview
              originalUrl={upload.imageFile.preview}
              resultUrl={removal.result?.url ?? null}
            />

            {hasError && (
              <ErrorDisplay
                message={upload.error || removal.state.error || ""}
                onDismiss={() => removal.reset()}
              />
            )}

            <ProcessingStatus status={removal.state.status} />

            <div className="flex flex-wrap items-center gap-4">
              <ModelSelector
                models={removal.models}
                selected={removal.selectedModel}
                onSelect={removal.setSelectedModel}
                disabled={isProcessing || isDone}
              />

              {!isDone && !isProcessing && (
                <button
                  onClick={handleProcess}
                  className="btn-primary"
                >
                  Удалить фон
                </button>
              )}

              {isDone && (
                <DownloadPanel
                  onDownload={removal.downloadResult}
                  onReset={handleReset}
                  format={removal.outputFormat}
                  onFormatChange={removal.setOutputFormat}
                />
              )}
            </div>
          </div>
        )}
      </main>
    </div>
  );
}
```

- [ ] **Шаг 2:** Настроить глобальные стили в `App.css`:

- Шахматный фон (checkerboard pattern) через CSS
- Тёмная/светлая тема через CSS переменные
- Минимальные глобальные стили

- [ ] **Шаг 3:** Обновить `main.tsx` — убрать лишние стили Vite-шаблона
- [ ] **Шаг 4:** Запустить `npm run dev`, проверить визуально что приложение открывается
- [ ] **Шаг 5:** Коммит: `feat(frontend): main app assembly`

---

## Task 9: Интеграция и полировка

### Task 9.1: Конфигурация запуска

**Файлы:**
- Модифицировать: `backend/app/main.py` (если нужно)

- [ ] **Шаг 1:** Создать `.env` из `.env.example` с дефолтными значениями
- [ ] **Шаг 2:** Проверить запуск бэкенда:

```bash
cd backend
.venv\Scripts\activate
uvicorn app.main:app --host 127.0.0.1 --port 8000 --reload
```

- [ ] **Шаг 3:** Проверить запуск фронтенда:

```bash
cd frontend
npm run dev
```

- [ ] **Шаг 4:** Проверить интеграцию — открыть `http://localhost:5173`, загрузить изображение, убедиться что фон удаляется
- [ ] **Шаг 5:** Коммит: `feat: end-to-end integration verified`

---

### Task 9.2: UX-полировка

**Файлы:**
- Модифицировать: компоненты по необходимости

- [ ] **Шаг 1:** Добавить поддержку вставки из буфера обмена (Ctrl+V) глобально в App.tsx
- [ ] **Шаг 2:** Добавить анимации переходов между состояниями (idle → preview → processing → done) через framer-motion AnimatePresence
- [ ] **Шаг 3:** Добавить toast-уведомления через sonner при успехе/ошибке
- [ ] **Шаг 4:** Добавить keyboard shortcuts: Ctrl+V (вставка), Escape (сброс), Enter (обработка)
- [ ] **Шаг 5:** Проверить адаптивность на разных размерах экрана (mobile, tablet, desktop)
- [ ] **Шаг 6:** Коммит: `feat(frontend): ux polish — animations, clipboard, keyboard shortcuts`

---

### Task 9.3: Обработка ошибок и edge cases

- [ ] **Шаг 1:** Backend: добавить таймаут на обработку (120 секунд), возвращать 504 при превышении
- [ ] **Шаг 2:** Frontend: показывать понятные сообщения при потере соединения с сервером
- [ ] **Шаг 3:** Frontend: ограничить повторные клики на кнопку обработки (debounce)
- [ ] **Шаг 4:** Backend: корректная обработка отмены запроса (клиент закрыл вкладку)
- [ ] **Шаг 5:** Тесты на edge cases:
  - Загрузка файла 0 байт
  - Загрузка повреждённого изображения
  - Одновременная обработка (backend должен обрабатывать последовательно)
  - Переключение модели во время обработки
- [ ] **Шаг 6:** Коммит: `feat: error handling and edge case coverage`

---

## Task 10: E2E-тесты

### Task 10.1: Playwright E2E

**Файлы:**
- Создать: `frontend/playwright.config.ts`
- Создать: `frontend/e2e/background-removal.spec.ts`
- Создать: `frontend/e2e/drag-and-drop.spec.ts`

- [ ] **Шаг 1:** Настроить `frontend/playwright.config.ts`:

```typescript
import { defineConfig, devices } from "@playwright/test";

export default defineConfig({
  testDir: "./e2e",
  fullyParallel: false,
  retries: 1,
  timeout: 60_000,
  use: {
    baseURL: "http://localhost:5173",
    trace: "on-first-retry",
  },
  projects: [
    {
      name: "chromium",
      use: { ...devices["Desktop Chrome"] },
    },
  ],
  webServer: [
    {
      command: "cd ../backend && .venv/Scripts/python -m uvicorn app.main:app --port 8000",
      port: 8000,
      reuseExistingServer: true,
    },
    {
      command: "npm run dev",
      port: 5173,
      reuseExistingServer: true,
    },
  ],
});
```

- [ ] **Шаг 2:** Написать E2E-тест `frontend/e2e/background-removal.spec.ts`:

```typescript
import { test, expect } from "@playwright/test";
import path from "path";

test.describe("Background Removal E2E", () => {
  test("health check page loads", async ({ page }) => {
    await page.goto("/");
    await expect(page.getByText(/background remover/i)).toBeVisible();
    await expect(page.getByText(/перетащите/i)).toBeVisible();
  });

  test("upload and process image", async ({ page }) => {
    await page.goto("/");

    // Тестовое изображение создаётся в фикстурах
    const fileInput = page.getByTestId("file-input");
    await fileInput.setInputFiles(path.join(__dirname, "fixtures", "test-photo.png"));

    await expect(page.getByAltText("Оригинал")).toBeVisible();

    await page.getByRole("button", { name: /удалить фон/i }).click();

    await expect(page.getByText(/скачать/i)).toBeVisible({ timeout: 120_000 });
    await expect(page.getByAltText("Результат")).toBeVisible();
  });
});
```

- [ ] **Шаг 3:** Создать тестовую фикстуру — генерировать простое PNG-изображение программно (в conftest или setup)
- [ ] **Шаг 4:** Написать тест drag-and-drop
- [ ] **Шаг 5:** Запустить E2E: `npx playwright test`
- [ ] **Шаг 6:** Коммит: `test: e2e tests with playwright`

---

## Task 11: Финальная проверка

### Task 11.1: Полный прогон тестов

- [ ] **Шаг 1:** Backend тесты:

```bash
cd backend
pytest --tb=short -q --cov=app --cov-report=term-missing
```

Ожидание: все тесты PASS, coverage > 80%

- [ ] **Шаг 2:** Frontend тесты:

```bash
cd frontend
npm run test -- --run --coverage
```

Ожидание: все тесты PASS

- [ ] **Шаг 3:** E2E тесты:

```bash
cd frontend
npx playwright test
```

Ожидание: все тесты PASS

- [ ] **Шаг 4:** Ручная проверка полного flow:
1. Открыть `http://localhost:5173`
2. Перетащить изображение → отобразился превью
3. Выбрать модель → модель изменилась
4. Нажать "Удалить фон" → спиннер → результат
5. Двигать слайдер сравнения → работает
6. Нажать "Скачать" → файл скачался
7. Нажать "Новое изображение" → интерфейс сброшен
8. Ctrl+V вставить изображение → работает
9. Попробовать невалидный файл → показывается ошибка

- [ ] **Шаг 5:** Удалить все временные тестовые файлы и артефакты
- [ ] **Шаг 6:** Финальный коммит: `release: v1.0.0 — production-ready background remover`

---

## Порядок запуска приложения

### Первый запуск

```bash
# 1. Backend
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt
uvicorn app.main:app --host 127.0.0.1 --port 8000

# 2. Frontend (в отдельном терминале)
cd frontend
npm install
npm run dev
```

### Последующие запуски

```bash
# Терминал 1: Backend
cd backend && .venv\Scripts\activate && uvicorn app.main:app --port 8000

# Терминал 2: Frontend
cd frontend && npm run dev
```

Открыть `http://localhost:5173` в браузере.
