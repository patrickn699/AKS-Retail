"""Consume OrderCreated events and simulate an outbound notification."""
import json, logging, os
import redis
logging.basicConfig(level=logging.INFO, format="%(asctime)s %(levelname)s %(message)s")

def handle_event(raw_event: str | bytes) -> None:
    """Decode one queue message and log its important fields."""
    if isinstance(raw_event, bytes):
        raw_event = raw_event.decode("utf-8")
    order = json.loads(raw_event)["data"]
    logging.info("NOTIFICATION order=%s customer=%s total=%s", order["id"], order["customer_email"], order["total"])

def consume_redis() -> None:
    client = redis.from_url(os.getenv("REDIS_URL", "redis://redis:6379/0"))
    while True:
        item = client.blpop("orders", timeout=10)
        if item:
            handle_event(item[1])
        else:
            logging.info("Waiting for orders")

if __name__ == "__main__":
    consume_redis()
