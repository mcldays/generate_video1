# Руководство по тестированию Kling AI Video Generator

## Сервис запущен и работает!

Сервер работает по адресу: **http://localhost:8001**

## Быстрый тест

### 1. Проверка здоровья сервиса

```bash
curl http://localhost:8001/health
```

Ответ:
```json
{"status":"healthy","timestamp":"2026-01-20T15:24:11+00:00"}
```

### 2. Генерация видео из текста

```bash
curl -X POST http://localhost:8001/api/v1/generate/text2video \
  -H "Content-Type: application/json" \
  -d '{
    "prompt": "A cute cat playing with a ball",
    "duration": 5,
    "aspect_ratio": "16:9",
    "cfg_scale": 0.5
  }'
```

Ответ:
```json
{
  "task_id": "842611060824743988",
  "status": "processing",
  "message": "Video generation started successfully",
  "created_at": "2026-01-20T15:24:11.715786+00:00"
}
```

**Сохраните task_id для проверки статуса!**

### 3. Проверка статуса задачи

```bash
curl http://localhost:8001/api/v1/tasks/842611060824743988
```

Когда видео готово:
```json
{
  "task_id": "842611060824743988",
  "status": "completed",
  "video_url": "https://v16-kling-fdl.klingai.com/...",
  "error": null,
  "created_at": "2026-01-20T15:24:11+00:00",
  "completed_at": "2026-01-20T15:25:30+00:00"
}
```

### 4. Скачивание готового видео

```bash
curl -o video.mp4 "URL_ИЗ_ПОЛЯ_video_url"
```

## Интерактивная документация (Swagger UI)

Откройте в браузере: **http://localhost:8001/docs**

Там вы можете:
- Протестировать все endpoints
- Увидеть примеры запросов
- Получить схемы данных

## Пример использования с Python

```python
import requests
import time

# 1. Создать задачу на генерацию
response = requests.post(
    "http://localhost:8001/api/v1/generate/text2video",
    json={
        "prompt": "A serene mountain landscape at sunset",
        "duration": 5,
        "aspect_ratio": "16:9",
        "cfg_scale": 0.5
    }
)

task_id = response.json()["task_id"]
print(f"Task created: {task_id}")

# 2. Ожидать завершения
while True:
    status = requests.get(
        f"http://localhost:8001/api/v1/tasks/{task_id}"
    ).json()

    if status["status"] == "completed":
        print(f"Video ready: {status['video_url']}")
        break
    elif status["status"] == "failed":
        print(f"Failed: {status['error']}")
        break

    print("Still processing...")
    time.sleep(10)

# 3. Скачать видео
if status["status"] == "completed":
    video_response = requests.get(status["video_url"])
    with open("output.mp4", "wb") as f:
        f.write(video_response.content)
    print("Video downloaded!")
```

## Параметры генерации

### model
- `kling-v1` - Стандартная модель (по умолчанию)
- `kling-v1-pro` - Продвинутая модель (лучшее качество, дороже)

### aspect_ratio
- `16:9` - Горизонтальное видео (по умолчанию)
- `9:16` - Вертикальное видео (для Instagram, TikTok)
- `1:1` - Квадратное видео

### duration
- `5` - 5 секунд (по умолчанию)
- `10` - 10 секунд

### cfg_scale
- Диапазон: `0.0` - `1.0`
- По умолчанию: `0.5`
- Более высокие значения = более точное следование промпту

### negative_prompt (опционально)
Что избегать в генерации:
```json
{
  "prompt": "A beautiful landscape",
  "negative_prompt": "people, buildings, cars"
}
```

### seed (опционально)
Для воспроизводимости результата:
```json
{
  "prompt": "A sunset",
  "seed": 12345
}
```

## Статусы задач

- `processing` - Видео генерируется
- `completed` - Видео готово, доступен video_url
- `failed` - Ошибка генерации, смотрите поле error

## Примеры промптов

### Хорошие промпты:
- "A serene ocean beach with gentle waves at sunset"
- "A cute puppy playing in a green park"
- "Mountain landscape with clouds moving across the sky"
- "City street at night with neon lights"

### Советы:
- Будьте конкретны в описании
- Указывайте движение ("waves crashing", "clouds moving")
- Описывайте освещение ("at sunset", "bright daylight")
- Избегайте сложных сцен с множеством объектов

## Остановка сервера

Если сервер запущен в фоновом режиме:
```bash
# Windows
taskkill //F //IM python.exe

# Linux/Mac
pkill -f "python.*main.py"
```

## Troubleshooting

### Видео не генерируется
- Проверьте, что Access Key и Secret Key правильные
- Проверьте баланс аккаунта Kling AI
- Проверьте логи сервера

### Ошибка 500
- Проверьте .env файл
- Убедитесь, что сервер перезапущен после изменений

### Видео долго генерируется
- Обычно занимает 1-5 минут
- Проверяйте статус каждые 10-15 секунд
