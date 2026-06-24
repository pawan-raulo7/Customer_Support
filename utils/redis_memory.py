import redis
from config import REDIS_HOST, REDIS_PORT, REDIS_DB
import logging

logger = logging.getLogger("RedisMemory")

# In-memory fallback if Redis is unavailable
_memory_fallback = {}

try:
    redis_client = redis.Redis(
        host=REDIS_HOST,
        port=REDIS_PORT,
        db=REDIS_DB,
        decode_responses=True,
        socket_connect_timeout=2
    )
    # Test connection
    redis_client.ping()
    USE_REDIS = True
except Exception as e:
    logger.warning(f"Redis not available at {REDIS_HOST}:{REDIS_PORT}. Using in-memory fallback. Error: {e}")
    USE_REDIS = False

CHAT_TTL_SECONDS = 60 * 60 * 24  # 24 hours


def get_conversation(chat_id: str) -> str:
    """
    Fetch full conversation history for a chat.
    """
    if USE_REDIS:
        try:
            key = f"chat:{chat_id}"
            messages = redis_client.lrange(key, 0, -1)
            return "\n".join(messages)
        except Exception:
            pass
    
    return "\n".join(_memory_fallback.get(chat_id, []))


def append_message(chat_id: str, role: str, message: str):
    """
    Append a message to the conversation history.
    """
    msg_formatted = f"{role}: {message}"
    
    if USE_REDIS:
        try:
            key = f"chat:{chat_id}"
            redis_client.rpush(key, msg_formatted)
            redis_client.expire(key, CHAT_TTL_SECONDS)
            return
        except Exception:
            pass
    
    if chat_id not in _memory_fallback:
        _memory_fallback[chat_id] = []
    _memory_fallback[chat_id].append(msg_formatted)
