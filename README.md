
```python
pip install uvicorn
uvicorn main:app --reload


cd C:\Users\PC\Desktop\вскодпапки\fastapi
python -m venv .venv
.\.venv\Scripts\python.exe -m pip install fastapi uvicorn
.\.venv\Scripts\python.exe -m uvicorn main:app --reload


@app.get("/items")        # GET — получить
@app.post("/items")       # POST — создать
@app.put("/items/{id}")   # PUT — полностью обновить
@app.patch("/items/{id}") # PATCH — частично обновить
@app.delete("/items/{id}")# DELETE — удалить
```
