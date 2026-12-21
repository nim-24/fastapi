from pathlib import Path
from tempfile import TemporaryDirectory
import unittest

from fastapi import Request
from sqlalchemy import create_engine
from sqlalchemy.orm import Session

import main


class UserItemsTest(unittest.TestCase):
    def test_user_items_and_template(self):
        with TemporaryDirectory() as folder:
            engine = create_engine("sqlite:///" + str(Path(folder) / "test.db"))
            main.Base.metadata.create_all(engine)
            with Session(engine) as db:
                user = main.create_user(main.User(name="Анна", items=[
                    main.Item(name="Книга", description="Учебник"),
                    main.Item(name="Ручка"),
                ]), db)
                self.assertEqual(len(user.items), 2)
                scope = {"type": "http", "scheme": "http", "server": ("localhost", 8000),
                         "path": "/", "root_path": "", "query_string": b"", "headers": [],
                         "router": main.app.router}
                response = main.home(Request(scope), user.id, db)
                html = response.body.decode("utf-8")
                for text in ("Анна", "Книга", "Ручка"):
                    self.assertIn(text, html)
                main.create_user_item(user.id, main.Item(name="Тетрадь"), db)
                db.refresh(user)
                self.assertEqual(len(user.items), 3)
            engine.dispose()


if __name__ == "__main__":
    unittest.main()
