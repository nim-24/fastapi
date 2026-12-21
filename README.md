# FastAPI Items

Учебное приложение с CRUD для items, SQLite, шаблонами Jinja2 и загрузкой PNG/JPG.

## Запуск

```powershell
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install -r requirements.txt
.\.venv\Scripts\python.exe -m uvicorn main:app --reload
```

Откройте http://127.0.0.1:8000/ для работы со страницей и http://127.0.0.1:8000/docs для проверки API.

## Что сделано

- POST /items/ создаёт элемент, GET /items/ возвращает список.
- GET, PUT, DELETE /items/{item_id} читают, обновляют и удаляют элемент.
- Pydantic проверяет входные данные. SQLite хранит элементы в items.db.
- Главная страница использует Jinja2 и CSS из static.
- POST /upload/ принимает PNG/JPG до 5 МБ и сохраняет файл в uploads.

Для проверки создайте элемент на главной странице, измените его и удалите. Затем выберите изображение и нажмите «Загрузить». Имя сохранённого файла появится на странице.

Основа — [GeeksforGeeks FastAPI CRUD](https://www.geeksforgeeks.org/python/fastapi-crud-operations/).

Автоматическая проверка после установки зависимостей

    .\.venv\Scripts\python.exe check_project.py
