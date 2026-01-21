# Docker инструкции

## Быстрый старт с Docker

### 1. Убедитесь, что у вас установлен Docker
```bash
docker --version
docker-compose --version
```

### 2. Создайте .env файл
```bash
cp .env.example .env
```

Отредактируйте `.env` и добавьте ваш API ключ:
```env
KLING_API_KEY=your_actual_api_key_here
KLING_API_BASE_URL=https://api.klingai.com
PORT=8000
```

### 3. Запуск с помощью Docker Compose (рекомендуется)

Сборка и запуск:
```bash
docker-compose up -d
```

Просмотр логов:
```bash
docker-compose logs -f
```

Остановка:
```bash
docker-compose down
```

Пересборка после изменений:
```bash
docker-compose up -d --build
```

### 4. Запуск с помощью Docker напрямую

Сборка образа:
```bash
docker build -t kling-video-generator .
```

Запуск контейнера:
```bash
docker run -d \
  --name kling-video-generator \
  -p 8000:8000 \
  -e KLING_API_KEY=your_api_key_here \
  -e KLING_API_BASE_URL=https://api.klingai.com \
  kling-video-generator
```

Или с использованием .env файла:
```bash
docker run -d \
  --name kling-video-generator \
  -p 8000:8000 \
  --env-file .env \
  kling-video-generator
```

## Доступ к приложению

После запуска, приложение будет доступно по адресу:
- API: http://localhost:8000
- Swagger документация: http://localhost:8000/docs
- ReDoc документация: http://localhost:8000/redoc

## Управление контейнерами

### Просмотр запущенных контейнеров
```bash
docker ps
```

### Просмотр логов
```bash
# Docker Compose
docker-compose logs -f

# Docker напрямую
docker logs -f kling-video-generator
```

### Остановка контейнера
```bash
# Docker Compose
docker-compose stop

# Docker напрямую
docker stop kling-video-generator
```

### Удаление контейнера
```bash
# Docker Compose
docker-compose down

# Docker напрямую
docker rm -f kling-video-generator
```

### Вход в контейнер для отладки
```bash
# Docker Compose
docker-compose exec video-generator /bin/bash

# Docker напрямую
docker exec -it kling-video-generator /bin/bash
```

## Сохранение сгенерированных видео

По умолчанию docker-compose.yml настроен на монтирование папки `./outputs` внутрь контейнера. Создайте эту папку, если хотите сохранять видео на хосте:

```bash
mkdir outputs
```

Затем измените код приложения для сохранения видео в `/app/outputs`.

## Многоступенчатая сборка (оптимизация размера образа)

Если вы хотите создать более оптимизированный образ, можно использовать многоступенчатую сборку. Создайте `Dockerfile.optimized`:

```dockerfile
# Стадия сборки
FROM python:3.11-slim as builder

WORKDIR /app
COPY requirements.txt .
RUN pip install --user --no-cache-dir -r requirements.txt

# Финальная стадия
FROM python:3.11-slim

WORKDIR /app

# Копируем только установленные пакеты из builder
COPY --from=builder /root/.local /root/.local
COPY . .

# Добавляем .local/bin в PATH
ENV PATH=/root/.local/bin:$PATH
ENV PYTHONUNBUFFERED=1

EXPOSE 8000
CMD ["python", "main.py"]
```

Сборка:
```bash
docker build -f Dockerfile.optimized -t kling-video-generator:optimized .
```

## Production развертывание

Для production окружения рекомендуется:

1. Использовать переменные окружения вместо .env файла
2. Настроить обратный прокси (nginx) перед приложением
3. Использовать Docker secrets для хранения API ключей
4. Настроить логирование в внешний сервис
5. Использовать orchestration системы (Kubernetes, Docker Swarm)

### Пример с nginx

Создайте `docker-compose.prod.yml`:

```yaml
version: '3.8'

services:
  video-generator:
    build: .
    container_name: kling-video-generator
    environment:
      - KLING_API_KEY=${KLING_API_KEY}
      - HOST=0.0.0.0
      - PORT=8000
    restart: unless-stopped
    networks:
      - app-network

  nginx:
    image: nginx:alpine
    container_name: nginx-proxy
    ports:
      - "80:80"
      - "443:443"
    volumes:
      - ./nginx.conf:/etc/nginx/nginx.conf:ro
    depends_on:
      - video-generator
    restart: unless-stopped
    networks:
      - app-network

networks:
  app-network:
    driver: bridge
```

## Troubleshooting

### Проблема: Контейнер не запускается
```bash
# Проверьте логи
docker-compose logs video-generator

# Проверьте, что порт не занят
netstat -an | grep 8000
```

### Проблема: API ключ не найден
Убедитесь, что:
1. Файл `.env` существует
2. В `.env` есть строка `KLING_API_KEY=...`
3. Переменная окружения правильно передается в контейнер

### Проблема: Большой размер образа
```bash
# Проверьте размер образа
docker images kling-video-generator

# Используйте .dockerignore для исключения ненужных файлов
# Используйте многоступенчатую сборку
```

### Очистка Docker ресурсов
```bash
# Удалить остановленные контейнеры
docker container prune

# Удалить неиспользуемые образы
docker image prune

# Удалить всё неиспользуемое
docker system prune -a
```
