# FastAPI и Redis

## Что сделано

- В `main.py` добавлен клиент Python Redis.
- По умолчанию приложение использует `redis://localhost:6379/0`. Адрес можно передать через переменную окружения `REDIS_URL`.
- Страница показывает «Redis подключён» или «Redis недоступен» по результату PING.
- Маршрут GET /redis/status возвращает JSON с полем connected.

## Проверка

Для реального подключения нужен работающий Redis-совместимый сервер. Варианты для Windows описаны в [документации Redis](https://redis.io/docs/latest/operate/oss_and_stack/install/install-redis/install-redis-on-windows/).

Из папки version 2

```powershell
..\.venv\Scripts\python.exe -m pip install -r requirements.txt
..\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Откройте http://127.0.0.1:8000/ или http://127.0.0.1:8000/redis/status .

Проверка обработки обоих состояний с подставным клиентом

```powershell
..\.venv\Scripts\python.exe -m unittest test_redis_status
```
