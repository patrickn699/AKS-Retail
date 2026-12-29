"""
Order orchestration API.

Responsibilities:
1. Validate products
2. Reserve inventory
3. Store orders in Azure SQL
4. Retrieve order history
5. Publish order events when enabled
"""

import json
import os
import uuid
import logging

from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

import httpx
import redis

from fastapi import FastAPI, HTTPException, Request, status
from pydantic import BaseModel, Field
from starlette.concurrency import run_in_threadpool

from app.database import get_connection


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

app = FastAPI(title="Order Service")

logger = logging.getLogger(__name__)

PRODUCT_URL = os.getenv(
    "PRODUCT_URL",
    "http://product-service.product.svc.cluster.local:8000"
)

INVENTORY_URL = os.getenv(
    "INVENTORY_URL",
    "http://inventory-service.inventory.svc.cluster.local:8000"
)

REDIS_URL = os.getenv(
    "REDIS_URL",
    "redis://redis.redis.svc.cluster.local:6379/0"
)

BUS_MODE = os.getenv("BUS_MODE", "redis")

# Internal Auth Service session-validation endpoint.
AUTH_ME_URL = os.getenv("AUTH_ME_URL")


# ==========================================
# REQUEST MODELS
# ==========================================

class OrderItem(BaseModel):
    product_id: int
    quantity: int = Field(gt=0, le=10)


class CreateOrderRequest(BaseModel):
    customer_email: str
    items: list[OrderItem] = Field(min_length=1)


# ==========================================
# EVENT PUBLISHING - EXISTING LOGIC
# ==========================================

def publish_event(event: dict[str, Any]) -> None:

    payload = json.dumps(event)

    if BUS_MODE == "servicebus":

        from azure.identity import DefaultAzureCredential

        from azure.servicebus import (
            ServiceBusClient,
            ServiceBusMessage
        )

        with ServiceBusClient(
            os.environ["SERVICEBUS_NAMESPACE"],
            DefaultAzureCredential()
        ) as client:

            with client.get_queue_sender(
                os.getenv("SERVICEBUS_QUEUE", "orders")
            ) as sender:

                sender.send_messages(
                    ServiceBusMessage(payload)
                )

        return

    redis.from_url(REDIS_URL).rpush(
        "orders",
        payload
    )


# ==========================================
# HEALTH ENDPOINTS
# ==========================================

@app.get("/health/live")
def liveness():

    return {"status": "ok"}


@app.get("/health/ready")
def readiness():

    return {"status": "ready"}


@app.get("/health/db")
def database_health():

    conn = None

    try:

        conn = get_connection()

        cursor = conn.cursor()

        cursor.execute("SELECT 1")

        result = cursor.fetchone()

        return {
            "status": "connected",
            "result": result[0]
        }

    except Exception:

        logger.exception("Azure SQL connection failed")

        raise HTTPException(
            status_code=503,
            detail="Database unavailable"
        )

    finally:

        if conn is not None:
            conn.close()


# ==========================================
# DATABASE - SAVE ORDER
# ==========================================

def save_order(order, item_prices):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        # Insert order header
        cursor.execute(
            """
            INSERT INTO dbo.Orders
            (
                OrderId,
                CustomerEmail,
                TotalAmount,
                Status,
                CreatedAt
            )
            VALUES (?, ?, ?, ?, ?)
            """,
            order["id"],
            order["customer_email"],
            Decimal(str(order["total"])),
            order["status"],
            datetime.fromisoformat(order["created_at"])
        )

        # Insert order items
        for item in order["items"]:

            cursor.execute(
                """
                INSERT INTO dbo.OrderItems
                (
                    OrderId,
                    ProductId,
                    Quantity,
                    UnitPrice
                )
                VALUES (?, ?, ?, ?)
                """,
                order["id"],
                item["product_id"],
                item["quantity"],
                item_prices[item["product_id"]]
            )

        # Commit both inserts together
        conn.commit()

    except Exception:

        conn.rollback()

        logger.exception("Order database transaction failed")

        raise

    finally:

        conn.close()


# ==========================================
# DATABASE - FETCH ORDER ITEMS
# ==========================================

def fetch_order_items(cursor, order_id):

    cursor.execute(
        """
        SELECT
            ProductId,
            Quantity,
            UnitPrice
        FROM dbo.OrderItems
        WHERE OrderId = ?
        ORDER BY OrderItemId
        """,
        order_id
    )

    return [
        {
            "product_id": row[0],
            "quantity": row[1],
            "unit_price": float(row[2])
        }
        for row in cursor.fetchall()
    ]


# ==========================================
# DATABASE - FETCH SINGLE ORDER
# ==========================================

def fetch_order(order_id):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                OrderId,
                CustomerEmail,
                TotalAmount,
                Status,
                CreatedAt
            FROM dbo.Orders
            WHERE OrderId = ?
            """,
            order_id
        )

        row = cursor.fetchone()

        if row is None:
            return None

        order = {
            "id": str(row[0]),
            "customer_email": row[1],
            "total": float(row[2]),
            "status": row[3],
            "created_at": row[4].isoformat(),
            "items": fetch_order_items(
                cursor,
                str(row[0])
            )
        }

        return order

    finally:

        conn.close()


# ==========================================
# DATABASE - FETCH ORDER HISTORY
# ==========================================

def fetch_order_history(customer_email):

    conn = get_connection()

    try:

        cursor = conn.cursor()

        cursor.execute(
            """
            SELECT
                OrderId,
                CustomerEmail,
                TotalAmount,
                Status,
                CreatedAt
            FROM dbo.Orders
            WHERE CustomerEmail = ?
            ORDER BY CreatedAt DESC
            """,
            customer_email
        )

        rows = cursor.fetchall()

        orders = []

        for row in rows:

            order_id = str(row[0])

            orders.append({
                "id": order_id,
                "customer_email": row[1],
                "total": float(row[2]),
                "status": row[3],
                "created_at": row[4].isoformat(),
                "items": fetch_order_items(
                    cursor,
                    order_id
                )
            })

        return orders

    finally:

        conn.close()


# ==========================================
# AUTHENTICATE ORDER HISTORY REQUESTS
# ==========================================

async def authenticated_email(request: Request):

    if not AUTH_ME_URL:

        raise HTTPException(
            status_code=503,
            detail="Authentication integration not configured"
        )

    # Forward the session cookie to the Auth Service.
    # Customer identity must be validated server-side.
    cookie = request.headers.get("cookie", "")

    try:

        async with httpx.AsyncClient(timeout=5.0) as client:

            response = await client.get(
                AUTH_ME_URL,
                headers={"cookie": cookie}
            )

    except httpx.RequestError:

        logger.exception("Authentication service unavailable")

        raise HTTPException(
            status_code=503,
            detail="Authentication service unavailable"
        )

    if response.status_code == 401:

        raise HTTPException(
            status_code=401,
            detail="Authentication required"
        )

    if response.status_code != 200:

        raise HTTPException(
            status_code=503,
            detail="Session validation failed"
        )

    try:

        email = response.json()["user"]["email"]

        if not isinstance(email, str) or not email:
            raise ValueError("Invalid email")

        return email

    except (KeyError, TypeError, ValueError):

        raise HTTPException(
            status_code=503,
            detail="Invalid authentication response"
        )


# ==========================================
# GET SINGLE ORDER
# ==========================================

@app.get("/orders/{order_id}")
async def get_order(order_id: uuid.UUID, request: Request):

    email = await authenticated_email(request)

    try:

        order = await run_in_threadpool(
            fetch_order,
            str(order_id)
        )

    except Exception:

        logger.exception("Failed to retrieve order")

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve order"
        )

    if order is None or order["customer_email"] != email:

        raise HTTPException(
            status_code=404,
            detail="Order not found"
        )

    return order


# ==========================================
# GET ALL ORDERS FOR CURRENT USER
# ==========================================

@app.get("/orders")
async def get_orders(request: Request):

    email = await authenticated_email(request)

    try:

        orders = await run_in_threadpool(
            fetch_order_history,
            email
        )

        return orders

    except Exception:

        logger.exception("Order history retrieval failed")

        raise HTTPException(
            status_code=503,
            detail="Unable to retrieve order history"
        )


# ==========================================
# CREATE ORDER
# ==========================================

@app.post(
    "/orders",
    status_code=status.HTTP_201_CREATED
)
async def create_order(request: CreateOrderRequest):

    total = Decimal("0.00")

    item_prices = {}

    # Existing product validation and inventory reservation
    async with httpx.AsyncClient(timeout=30.0) as client:

        for item in request.items:

            product_response = await client.get(
                f"{PRODUCT_URL}/products/{item.product_id}"
            )

            if product_response.status_code != 200:

                raise HTTPException(
                    status_code=400,
                    detail=f"Unknown product {item.product_id}"
                )

            product = product_response.json()

            reservation = await client.post(
                f"{INVENTORY_URL}/inventory/reserve",
                json=item.model_dump()
            )

            if reservation.status_code != 200:

                raise HTTPException(
                    status_code=409,
                    detail=f"Cannot reserve product {item.product_id}"
                )

            price = Decimal(str(product["price"]))

            item_prices[item.product_id] = price

            total += price * item.quantity

    # Generate order
    order_id = str(uuid.uuid4())

    order = {
        "id": order_id,
        "customer_email": request.customer_email,
        "items": [
            item.model_dump()
            for item in request.items
        ],
        "total": float(total),
        "status": "CREATED",
        "created_at": datetime.now(
            timezone.utc
        ).isoformat()
    }

    # Save order in Azure SQL
    try:

        await run_in_threadpool(
            save_order,
            order,
            item_prices
        )

    except Exception:

        raise HTTPException(
            status_code=503,
            detail="Unable to save order"
        )

    # Existing event publishing remains disabled
    # publish_event({
    #     "type": "OrderCreated",
    #     "data": order
    # })

    return order