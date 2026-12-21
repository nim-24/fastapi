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

## Счётчик посещений

Каждое открытие главной страницы увеличивает счётчик текущего браузера через Redis INCR. Идентификатор хранится в cookie `visit_id`, значение — в ключе `visits:<id>`. При удалении cookie браузер получит новый счётчик.

Вся работа с Redis находится в `services/redis_service.py`. Функции `get_client_key`, `increment_visits` и `get_visit_count` вызываются из `main.py`. При недоступном Redis страница продолжает работать и показывает «Недоступно».

Для проверки запустите Redis и приложение, затем обновите главную страницу несколько раз. Число должно увеличиваться. Автоматические тесты с подставным клиентом запускаются командой

```powershell
..\.venv\Scripts\python.exe -m unittest test_visits test_redis_status
```
