# License Monitor MVP

Маленький веб-сервер для контроля сроков действия лицензий.

## Что умеет

- показывает список лицензий на веб-странице
- считает остаток дней до окончания
- автоматически присваивает статус: `active`, `warning`, `critical`, `urgent`, `expired`
- отдаёт JSON API
- позволяет вручную добавить лицензию через HTML-форму
- хранит данные в SQLite

## Структура

- `app/main.py` — FastAPI приложение
- `app/models.py` — модель лицензий
- `app/crud.py` — логика расчёта статусов и работы с БД
- `app/templates/index.html` — веб-страница
- `app/static/style.css` — стили
- `data/licenses.db` — SQLite база (создастся автоматически)

## Быстрый запуск без Docker

```bash
cd license_monitor_mvp
python -m venv .venv
source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env
uvicorn app.main:app --host 0.0.0.0 --port 8000
```

Открыть в браузере:

```text
http://IP_СЕРВЕРА:8000/
```

## Запуск через Docker Compose

```bash
cd license_monitor_mvp
cp .env.example .env
docker compose up -d --build
```

## API

### Получить все лицензии

```text
GET /api/licenses
```

### Получить лицензии, истекающие за N дней

```text
GET /api/licenses/expiring?days=30
```

### Проверка сервиса

```text
GET /health
```

## Логика статусов

- `expired` — срок уже истёк
- `urgent` — осталось <= 7 дней
- `critical` — осталось <= 30 дней
- `warning` — осталось <= warning_days
- `active` — всё остальное

## Что логично добавить дальше

1. Редактирование и удаление записей
2. Авторизацию через nginx basic auth
3. Отправку email или Telegram уведомлений
4. Импорт из Excel/CSV
5. Автосбор SSL-сертификатов и доменов
