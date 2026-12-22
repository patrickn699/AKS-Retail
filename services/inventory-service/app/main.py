"""Inventory API with thread-safe, learning-only in-memory stock."""
from threading import Lock
from fastapi import FastAPI, HTTPException, status
from pydantic import BaseModel, Field

app = FastAPI(title="Inventory Service")
stock: dict[int, int] = {1: 20, 2: 15, 3: 10}
stock_lock = Lock()

class ReservationRequest(BaseModel):
    """Expected JSON body for a reservation."""
    product_id: int
    quantity: int = Field(gt=0, le=10)

@app.get("/health/live")
def liveness():
    return {"status": "ok"}

@app.get("/health/ready")
def readiness():
    return {"status": "ready"}

@app.get("/inventory/{product_id}")
def get_stock(product_id: int):
    return {"product_id": product_id, "available": stock.get(product_id, 0)}

@app.post("/inventory/reserve")
def reserve_stock(request: ReservationRequest):
    """Decrease stock atomically inside this Python process."""
    with stock_lock:
        available = stock.get(request.product_id, 0)
        if available < request.quantity:
            raise HTTPException(status.HTTP_409_CONFLICT, "Insufficient inventory")
        remaining = available - request.quantity
        stock[request.product_id] = remaining
    return {"reserved": True, "remaining": remaining}
