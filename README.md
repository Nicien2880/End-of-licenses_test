# End of Licenses Test

Мини-сервис для ручного учёта лицензий, сроков окончания и количества используемых лицензий.

Сервис работает без Docker и слушает порт `8000`.

## Возможности

- Веб-страница со списком лицензий.
- Ручное добавление лицензий.
- Ручное удаление лицензий.
- Расчёт свободных лицензий.
- Расчёт процента использования.
- Расчёт количества дней до окончания.
- API для Zabbix/интеграций.
- Healthcheck.

## Структура

```text
End-of-licenses_test/
├── app.py
├── requirements.txt
├── data/
│   └── licenses.json
├── templates/
│   ├── base.html
│   ├── index.html
│   └── add.html
└── static/
    └── style.css
```

## Установка на RED OS 8

```bash
sudo dnf install -y python3 python3-pip
```

Создать виртуальное окружение:

```bash
python3 -m venv venv
source venv/bin/activate
```

Установить зависимости:

```bash
pip install -r requirements.txt
```

Если `venv` недоступен, можно установить Flask глобально:

```bash
pip3 install -r requirements.txt
```

## Запуск

```bash
python3 app.py
```

Сервис будет доступен:

```text
http://SERVER_IP:8000/
```

## Endpoint'ы

Главная страница:

```text
GET /
```

Добавление лицензии:

```text
GET /add
POST /add
```

Удаление лицензии:

```text
POST /delete/<license_id>
```

API:

```text
GET /api/licenses
```

Healthcheck:

```text
GET /health
```

## Пример API

```json
{
  "status": "ok",
  "summary": {
    "count": 1,
    "expired": 0,
    "critical": 0,
    "high": 0,
    "warning": 0,
    "ok": 1,
    "unknown": 0
  },
  "licenses": [
    {
      "name": "Vinteo",
      "total": 50,
      "used": 32,
      "free": 18,
      "utilization": 64.0,
      "days_left": 225,
      "status": "ok"
    }
  ]
}
```

## Systemd service

Создать файл:

```bash
sudo nano /etc/systemd/system/license-monitor.service
```

Пример:

```ini
[Unit]
Description=License Monitor Flask Service
After=network.target

[Service]
User=root
WorkingDirectory=/opt/End-of-licenses_test
ExecStart=/usr/bin/python3 /opt/End-of-licenses_test/app.py
Restart=always
RestartSec=5

[Install]
WantedBy=multi-user.target
```

Включить автозапуск:

```bash
sudo systemctl daemon-reload
sudo systemctl enable --now license-monitor
sudo systemctl status license-monitor
```

## Проверка

```bash
curl http://127.0.0.1:8000/health
curl http://127.0.0.1:8000/api/licenses
```

## Следующие доработки

- Редактирование записей.
- Загрузка из Excel.
- Авторизация через Nginx Basic Auth.
- Отдельные endpoints для Zabbix.
- Фильтры и поиск по таблице.
