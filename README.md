# Kling AI Video Generator

Веб-сервис на Python для генерации видео с помощью Kling AI API.

## Возможности

- **Text-to-Video**: Генерация видео из текстового описания
- **Image-to-Video**: Создание видео из изображения с анимацией
- **REST API**: Простой веб-интерфейс для интеграции
- **Асинхронная обработка**: Поддержка длительных операций генерации
- **Отслеживание задач**: Проверка статуса и получение готовых видео

## Установка

### 1. Клонируйте репозиторий и перейдите в директорию

```bash
cd generate_video
```

### 2. Создайте виртуальное окружение

```bash
python -m venv venv

# Windows
venv\Scripts\activate

# Linux/Mac
source venv/bin/activate
```

### 3. Установите зависимости

```bash
pip install -r requirements.txt
```

### 4. Настройте переменные окружения

Скопируйте файл `.env.example` в `.env`:

```bash
cp .env.example .env
```

Отредактируйте `.env` и добавьте ваш API ключ Kling AI:

```env
KLING_API_KEY=your_actual_api_key_here
KLING_API_BASE_URL=https://api.klingai.com
HOST=0.0.0.0
PORT=8000
```

## Использование

### Запуск веб-сервиса

```bash
python main.py
```

Сервис будет доступен по адресу: `http://localhost:8000`

Документация API (Swagger): `http://localhost:8000/docs`

### API Endpoints

#### 1. Генерация видео из текста

**POST** `/api/v1/generate/text2video`

```json
{
  "prompt": "A beautiful sunset over the ocean with waves gently crashing on the beach",
  "model": "kling-v1",
  "aspect_ratio": "16:9",
  "duration": 5,
  "cfg_scale": 7.5,
  "negative_prompt": "low quality, blurry",
  "seed": 42
}
```

**Ответ:**
```json
{
  "task_id": "abc123...",
  "status": "processing",
  "message": "Video generation started successfully",
  "created_at": "2026-01-20T14:30:00"
}
```

#### 2. Генерация видео из изображения

**POST** `/api/v1/generate/image2video`

```json
{
  "image_url": "https://example.com/image.jpg",
  "prompt": "Make the scene come alive with gentle movement",
  "model": "kling-v1",
  "duration": 5,
  "cfg_scale": 7.5
}
```

#### 3. Проверка статуса задачи

**GET** `/api/v1/tasks/{task_id}`

**Ответ (в процессе):**
```json
{
  "task_id": "abc123...",
  "status": "processing",
  "video_url": null,
  "created_at": "2026-01-20T14:30:00",
  "completed_at": null
}
```

**Ответ (завершено):**
```json
{
  "task_id": "abc123...",
  "status": "completed",
  "video_url": "https://kling.ai/videos/abc123.mp4",
  "created_at": "2026-01-20T14:30:00",
  "completed_at": "2026-01-20T14:32:00"
}
```

#### 4. Список всех задач

**GET** `/api/v1/tasks`

### Примеры использования

#### С помощью curl

```bash
# Генерация видео
curl -X POST "http://localhost:8000/api/v1/generate/text2video" \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A cat playing with a ball of yarn",
    "duration": 5,
    "aspect_ratio": "16:9"
  }'

# Проверка статуса
curl "http://localhost:8000/api/v1/tasks/YOUR_TASK_ID"
```

#### С помощью Python requests

```python
import requests
import time

# Генерация видео
response = requests.post(
    "http://localhost:8000/api/v1/generate/text2video",
    json={
        "prompt": "A beautiful mountain landscape with clouds",
        "duration": 5,
        "aspect_ratio": "16:9",
        "cfg_scale": 7.5
    }
)
task_id = response.json()["task_id"]
print(f"Task ID: {task_id}")

# Ожидание завершения
while True:
    status_response = requests.get(f"http://localhost:8000/api/v1/tasks/{task_id}")
    status = status_response.json()

    if status["status"] == "completed":
        print(f"Video URL: {status['video_url']}")
        break
    elif status["status"] == "failed":
        print(f"Failed: {status.get('error')}")
        break

    print("Still processing...")
    time.sleep(10)
```

### Прямое использование клиента (без веб-сервиса)

Вы также можете использовать Kling AI клиент напрямую:

```bash
python example_usage.py
```

Или в своем коде:

```python
import asyncio
from kling_client import KlingAIClient, KlingModel, AspectRatio, Duration

async def generate():
    client = KlingAIClient(api_key="your_api_key")

    # Генерация видео
    result = await client.generate_video(
        prompt="A serene forest with sunlight filtering through trees",
        model=KlingModel.STANDARD,
        aspect_ratio=AspectRatio.RATIO_16_9,
        duration=Duration.SHORT
    )

    # Ожидание завершения
    task_id = result["task_id"]
    final = await client.wait_for_completion(task_id)

    # Скачивание
    await client.download_video(final["video_url"], "output.mp4")

asyncio.run(generate())
```

## Параметры генерации

### Модели
- `kling-v1` - Стандартная модель
- `kling-v1-pro` - Продвинутая модель (лучшее качество)

### Соотношения сторон
- `16:9` - Горизонтальное (стандартное видео)
- `9:16` - Вертикальное (для социальных сетей)
- `1:1` - Квадратное

### Длительность
- `5` - 5 секунд
- `10` - 10 секунд

### CFG Scale
- Диапазон: 1.0 - 20.0
- По умолчанию: 7.5
- Более высокие значения = более точное следование промпту

## Структура проекта

```
generate_video/
├── main.py              # FastAPI веб-сервис
├── kling_client.py      # Клиент для Kling AI API
├── config.py            # Настройки приложения
├── example_usage.py     # Примеры использования
├── requirements.txt     # Зависимости Python
├── .env.example         # Пример файла окружения
├── .gitignore          # Git ignore правила
└── README.md           # Документация
```

## Troubleshooting

### Ошибка "API key not found"
Убедитесь, что файл `.env` создан и содержит корректный `KLING_API_KEY`.

### Таймаут при генерации
Генерация видео может занять несколько минут. Используйте endpoint `/api/v1/tasks/{task_id}` для проверки статуса.

### Ошибки импорта
Убедитесь, что виртуальное окружение активировано и все зависимости установлены:
```bash
pip install -r requirements.txt
```

## Дальнейшее развитие

- [ ] Добавить базу данных для хранения задач (Redis/PostgreSQL)
- [ ] Реализовать webhook уведомления при завершении
- [ ] Добавить аутентификацию и лимиты запросов
- [ ] Создать фронтенд интерфейс
- [ ] Добавить batch обработку нескольких видео
- [ ] Интеграция с облачным хранилищем (S3, GCS)

## Лицензия

MIT

## Поддержка

По вопросам обращайтесь к документации Kling AI API или создавайте issues в репозитории.
