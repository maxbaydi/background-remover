<p align="center">
  <img src="branding/logo-transparent.png" alt="Background Remover" width="128">
</p>

<h1 align="center">Background Remover</h1>

<p align="center">
  Десктопное приложение для удаления фона с изображений.<br>
  Работает полностью локально — без интернета, без облака, без подписок.
</p>

<p align="center">
  <a href="https://github.com/maxbaydi/background-remover/releases/latest">
    <img src="https://img.shields.io/github/v/release/maxbaydi/background-remover?style=flat-square" alt="Release">
  </a>
  <img src="https://img.shields.io/badge/platform-Windows-blue?style=flat-square" alt="Platform">
  <img src="https://img.shields.io/badge/license-MIT-green?style=flat-square" alt="License">
</p>

---

## Что это

Приложение убирает фон с фотографий и картинок прямо на вашем компьютере. Вся обработка идёт через нейросеть локально — ничего никуда не отправляется.

**Кому полезно:** дизайнерам, маркетологам, контент-мейкерам, продавцам на маркетплейсах — всем, кому нужно быстро вырезать объект с фона без Photoshop.

## Возможности

- **7 моделей нейросетей** на выбор — от быстрых до максимально точных
- **Сравнение до/после** — ползунок для визуального сравнения оригинала и результата
- **Зум** — колесо мыши для детального осмотра результата
- **Drag & Drop** — перетащите изображение в окно, чтобы начать; перетащите новое прямо поверх — оно заменит текущее
- **Сохранение в PNG / WebP** — выбирайте формат при скачивании
- **Живой статус** — видно что происходит: загрузка модели, удаление фона, кодирование
- **Без интернета** — после первого скачивания модели всё работает офлайн

## Установка

1. Скачайте `BackgroundRemoverSetup.exe` со [страницы релизов](https://github.com/maxbaydi/background-remover/releases/latest)
2. Запустите установщик, следуйте инструкциям
3. Откройте **Background Remover** из меню «Пуск»

> При первом использовании приложение скачает выбранную нейросеть (~50–200 МБ в зависимости от модели). После этого модель кэшируется и работает офлайн.

## Как пользоваться

1. Перетащите изображение в окно приложения (или нажмите для выбора файла)
2. Выберите модель нейросети из выпадающего списка
3. Нажмите **«Удалить фон»**
4. Сравните результат с оригиналом ползунком, приблизьте колесом мыши
5. Нажмите **«Сохранить результат»**

Хотите попробовать другую модель? Просто выберите её в списке — предыдущая выгрузится из памяти, загрузится новая, и можно повторить.

## Модели

| Модель | Для чего |
|--------|----------|
| **BiRefNet General** | Лучшее качество для любых изображений |
| **BiRefNet Portrait** | Оптимизирована под портреты |
| **IS-Net General** | Хороший баланс скорости и качества |
| **U2-Net** | Классическая модель, проверена временем |
| **U2-Net Human** | Специализация на людях |
| **BRIA RMBG** | Хорошо работает с коммерческими фото |
| **Silueta** | Самая быстрая из доступных |

## Поддерживаемые форматы

**Входные:** PNG, JPEG, WebP, BMP, TIFF (до 20 МБ)
**Выходные:** PNG (с прозрачностью), WebP

## Технический стек

| Компонент | Технологии |
|-----------|------------|
| Бэкенд | Python, FastAPI, rembg, ONNX Runtime |
| Фронтенд | React 19, TypeScript, Tailwind CSS, Framer Motion |
| Десктоп | pywebview (нативное окно без Electron) |
| Сборка | PyInstaller + Inno Setup |

## Разработка

### Требования

- Python 3.12+
- Node.js 20+

### Быстрый старт

```bash
# Клонировать
git clone https://github.com/maxbaydi/background-remover.git
cd background-remover

# Бэкенд
cd backend
python -m venv .venv
.venv\Scripts\activate
pip install -r requirements.txt

# Фронтенд
cd ../frontend
npm install
npm run build

# Запуск
cd ..
python run.py
```

### Тесты

```bash
# Бэкенд
cd backend
python -m pytest

# Фронтенд
cd frontend
npm test
```

### Сборка установщика

```bash
python build_desktop.py
```

Результат: `installer-output/BackgroundRemoverSetup.exe`

## Структура проекта

```
├── backend/              # FastAPI сервер + ML обработка
│   ├── app/
│   │   ├── api/          # HTTP эндпоинты
│   │   ├── services/     # Бизнес-логика (модели, обработка)
│   │   └── utils/        # Валидация, константы
│   └── tests/
├── frontend/             # React приложение
│   ├── src/
│   │   ├── components/   # UI компоненты
│   │   ├── hooks/        # React хуки
│   │   └── services/     # API клиент
│   └── tests/
├── branding/             # Логотип и иконка
├── installer/            # Inno Setup скрипт
├── desktop_app.py        # Точка входа desktop-версии
├── build_desktop.py      # Скрипт сборки
└── run.py                # Запуск для разработки
```

## Лицензия

MIT
