import os
from uuid import UUID, uuid4

from redis import Redis
from redis.backoff import NoBackoff
from redis.exceptions import RedisError
from redis.retry import Retry

redis_client = Redis.from_url(
    os.environ.get("REDIS_URL", "redis://localhost:6379/0"),
    socket_connect_timeout=1,
    socket_timeout=1,
    retry=Retry(NoBackoff(), 0),
)


def get_client_key(client_id: str | None) -> str:
    """Return a Redis key for this browser, creating an ID when needed."""
    try:
        identifier = UUID(client_id).hex if client_id else uuid4().hex
    except ValueError:
        identifier = uuid4().hex
    return f"visits:{identifier}"


def increment_visits(key: str) -> int | None:
    try:
        return int(redis_client.incr(key))
    except RedisError:
        return None


def get_visit_count(key: str) -> int | None:
    try:
        return int(redis_client.get(key) or 0)
    except RedisError:
        return None


def redis_connected() -> bool:
    try:
        return bool(redis_client.ping())
    except RedisError:
        return False


def close_redis() -> None:
    redis_client.close()
