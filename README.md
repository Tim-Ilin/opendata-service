# Сервис определения оператора связи

Определяет оператора и регион для российских номеров телефона.

## Возможности
- Веб-интерфейс
- REST API
- Ежедневное автоматическое обновление данных
- Кэширование через Redis

## Быстрый старт

### Локально
```bash
# Создание виртуального окружения с UV
python -m uv venv .venv
source .venv/bin/activate  # Linux/Mac
# .venv\Scripts\activate  # Windows

cp .env.example .env
python manage.py migrate
python manage.py update_phone_ranges
python manage.py runserver
```

### Docker
```bash
docker-compose up -d
```

### Запуск Celery (локально)
```bash
# В отдельном терминале
celery -A config worker --loglevel=info

# В другом терминале
celery -A config beat --loglevel=info
```

## API
- `GET /api/lookup/{phone}` - Проверка номера
- `GET /api/status/` - Статус системы

## Конфигурация
Установите в `.env`:
- База данных: `POSTGRES_*`
- Redis: `REDIS_URL`
- Расписание обновлений: `UPDATE_HOUR`/`UPDATE_MINUTE`

## Лицензия
MIT
