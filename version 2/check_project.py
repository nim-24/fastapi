import json, tempfile, threading, time, socket, urllib.request, urllib.error
from pathlib import Path
import fastapi.main as main, uvicorn
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

with tempfile.TemporaryDirectory() as tmp:
    main.engine = create_engine("sqlite:///" + str(Path(tmp) / "test.db"), connect_args={"check_same_thread": False})
    main.SessionLocal = sessionmaker(bind=main.engine)
    main.UPLOAD_DIR = Path(tmp)
    sock = socket.socket()
    sock.bind(("127.0.0.1", 0))
    port = sock.getsockname()[1]
    server = uvicorn.Server(uvicorn.Config(main.app, log_level="error"))
    thread = threading.Thread(target=lambda: server.run(sockets=[sock]), daemon=True)
    thread.start()
    try:
        for _ in range(100):
            if server.started: break
            time.sleep(.1)
        assert server.started
        base = f"http://127.0.0.1:{port}"
        def call(path, method="GET", data=None, headers=None):
            req = urllib.request.Request(base + path, data=data, method=method, headers=headers or {})
            with urllib.request.urlopen(req) as res: return res.read()
        def item(method, path, name):
            return json.loads(call(path, method, json.dumps({"name": name, "description": "test"}).encode(), {"Content-Type": "application/json"}))
        assert b"item-form" in call("/")
        assert b"system-ui" in call("/static/style.css")
        assert b"users/" in call("/static/app.js")
        created = item("POST", "/items/", "First")
        path = "/items/" + str(created["id"])
        assert json.loads(call(path))["name"] == "First"
        assert any(x["id"] == created["id"] for x in json.loads(call("/items/")))
        assert item("PUT", path, "Updated")["name"] == "Updated"
        call(path, "DELETE")
        assert all(x["id"] != created["id"] for x in json.loads(call("/items/")))
        png = b"\x89PNG\r\n\x1a\n" + b"example"
        body = b'--boundary\r\nContent-Disposition: form-data; name="file"; filename="test.png"\r\nContent-Type: image/png\r\n\r\n' + png + b'\r\n--boundary--\r\n'
        result = json.loads(call("/upload/", "POST", body, {"Content-Type": "multipart/form-data; boundary=boundary"}))
        assert (Path(tmp) / result["filename"]).read_bytes() == png
        print("PASS: page, CSS, JS, CRUD, PNG upload")
    finally:
        server.should_exit = True
        thread.join(10)
        main.engine.dispose()
