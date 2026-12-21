import unittest
from unittest.mock import patch

from redis.exceptions import ConnectionError

import main


class RedisStatusTest(unittest.TestCase):
    def test_connected(self):
        with patch.object(main.redis_service.redis_client, "ping", return_value=True):
            self.assertEqual(main.redis_status(), {"connected": True})

    def test_unavailable(self):
        with patch.object(main.redis_service.redis_client, "ping", side_effect=ConnectionError()):
            self.assertEqual(main.redis_status(), {"connected": False})


if __name__ == "__main__":
    unittest.main()
