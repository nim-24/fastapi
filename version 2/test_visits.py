import unittest
from unittest.mock import patch

from redis.exceptions import ConnectionError

from services import redis_service


class VisitCounterTest(unittest.TestCase):
    def test_client_key_is_reused(self):
        key = redis_service.get_client_key(None)
        self.assertEqual(key, redis_service.get_client_key(key.split(":")[1]))
        self.assertNotEqual(key, redis_service.get_client_key(None))

    def test_increment_and_read(self):
        key = redis_service.get_client_key(None)
        with patch.object(redis_service.redis_client, "incr", return_value=2) as increment:
            self.assertEqual(redis_service.increment_visits(key), 2)
            increment.assert_called_once_with(key)
        with patch.object(redis_service.redis_client, "get", return_value=b"2"):
            self.assertEqual(redis_service.get_visit_count(key), 2)

    def test_redis_unavailable(self):
        with patch.object(redis_service.redis_client, "incr", side_effect=ConnectionError()):
            self.assertIsNone(redis_service.increment_visits("visits:test"))
        with patch.object(redis_service.redis_client, "get", side_effect=ConnectionError()):
            self.assertIsNone(redis_service.get_visit_count("visits:test"))


if __name__ == "__main__":
    unittest.main()
