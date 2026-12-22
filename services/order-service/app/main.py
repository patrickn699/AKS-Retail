"""Order orchestration API: validate, reserve, store, then publish an event."""
import json, os, uuid
from datetime import datetime, timezone
from typing import Any
import httpx, redis
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Order Service")
PRODUCT_URL = os.getenv("PRODUCT_URL", "http://product-service.product.svc.cluster.local:8000")
INVENTORY_URL = os.getenv("INVENTORY_URL", "http://inventory-service.inventory.svc.cluster.local:8000")
REDIS_URL = os.getenv("REDIS_URL", "redis://redis.redis.svc.cluster.local:6379/0")
BUS_MODE = os.getenv("BUS_MODE", "redis")
orders: dict[str, dict[str, Any]] = {}

class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=10)

class CreateOrderRequest(BaseModel):
    customer_email: str
    items: list[OrderItem] = Field(min_length=1)

def publish_event(event: dict[str, Any]) -> None:
    """Use Redis locally, or passwordless Azure Service Bus in AKS."""
    payload = json.dumps(event)
    if BUS_MODE == "servicebus":
        from azure.identity import DefaultAzureCredential
        from azure.servicebus import ServiceBusClient, ServiceBusMessage
        with ServiceBusClient(os.environ["SERVICEBUS_NAMESPACE"], DefaultAzureCredential()) as client:
            with client.get_queue_sender(os.getenv("SERVICEBUS_QUEUE", "orders")) as sender:
                sender.send_messages(ServiceBusMessage(payload))
        return
    redis.from_url(REDIS_URL).rpush("orders", payload)

@app.get("/health/live")
def liveness(): return {"status": "ok"}

@app.get("/health/ready")
def readiness(): return {"status": "ready"}

@app.get("/orders/{order_id}")
def get_order(order_id: str):
    order = orders.get(order_id)
    if order is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Order not found")
    return order

@app.post("/orders", status_code=status.HTTP_201_CREATED)
async def create_order(request: CreateOrderRequest):
    """Coordinate synchronous HTTP calls, then emit an asynchronous event."""
    total = 0.0
    async with httpx.AsyncClient(timeout=30.0) as client:
        for item in request.items:
            product_response = await client.get(f"{PRODUCT_URL}/products/{item.product_id}")
            if product_response.status_code != 200:
                raise HTTPException(400, f"Unknown product {item.product_id}")
            reservation = await client.post(f"{INVENTORY_URL}/inventory/reserve", json=item.model_dump())
            if reservation.status_code != 200:
                raise HTTPException(409, f"Cannot reserve product {item.product_id}")
            total += product_response.json()["price"] * item.quantity

    order_id = str(uuid.uuid4())
    order = {
        "id": order_id,
        "customer_email": request.customer_email,
        "items": [item.model_dump() for item in request.items],
        "total": total,
        "status": "CREATED",
        "created_at": datetime.now(timezone.utc).isoformat(),
    }
    orders[order_id] = order
    #publish_event({"type": "OrderCreated", "data": order})
    return order
