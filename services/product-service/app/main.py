"""Product catalogue API. Data is in memory for a focused AKS lab."""
from fastapi import FastAPI, HTTPException
from app.database import get_connection

app = FastAPI()

@app.get("/health/live")
def liveness() -> dict[str, str]:
    """Kubernetes restarts the container when this repeatedly fails."""
    return {"status": "ok"}

@app.get("/health/ready")
def readiness() -> dict[str, str]:
    """Kubernetes sends traffic only while this endpoint succeeds."""
    return {"status": "ready"}


@app.get("/products")
def get_products():

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute("""
            SELECT id, name, description, price
            FROM Products
        """)

        products = []

        for row in cursor.fetchall():
            products.append({
                "id": row.id,
                "name": row.name,
                "description": row.description,
                "price": float(row.price)
            })

        return products

    finally:
        cursor.close()
        conn.close()

@app.get("/products/{product_id}")
def get_product(product_id: int):

    conn = get_connection()
    cursor = conn.cursor()

    try:
        cursor.execute(
            """
            SELECT id, name, description, price
            FROM Products
            WHERE id = ?
            """,
            product_id
        )

        row = cursor.fetchone()

        if not row:
            raise HTTPException(
                status_code=404,
                detail="Product not found"
            )

        return {
            "id": row.id,
            "name": row.name,
            "description": row.description,
            "price": float(row.price)
        }

    finally:
        cursor.close()
        conn.close()