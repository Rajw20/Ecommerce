from fastapi import FastAPI, HTTPException
from pydantic import BaseModel, Field
from database.connection import get_connection

app = FastAPI(title="E-Commerce Management API", version="0.1.0")


class ProductCreate(BaseModel):
    product_name: str = Field(min_length=1, max_length=100)
    category: str = Field(min_length=1, max_length=50)
    price: float = Field(gt=0)
    stock: int = Field(ge=0)
    description: str = Field(default="", max_length=500)


@app.get("/")
def home():
    return {"message": "E-Commerce API is running", "docs": "/docs"}


@app.get("/health")
def health():
    return {"status": "ok"}


@app.get("/products")
def list_products():
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    SELECT product_id, product_name, category,
                           price, stock, description
                    FROM products
                    ORDER BY product_id
                """)
                rows = cursor.fetchall()
                return [
                    {
                        "product_id": row[0],
                        "product_name": row[1],
                        "category": row[2],
                        "price": float(row[3]),
                        "stock": row[4],
                        "description": row[5] or "",
                    }
                    for row in rows
                ]
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Database operation failed: {exc}") from exc


@app.post("/products", status_code=201)
def create_product(product: ProductCreate):
    try:
        with get_connection() as connection:
            with connection.cursor() as cursor:
                cursor.execute("""
                    INSERT INTO products
                        (product_name, category, price, stock, description)
                    VALUES (:name, :category, :price, :stock, :description)
                    RETURNING product_id INTO :new_id
                """, {
                    "name": product.product_name,
                    "category": product.category,
                    "price": product.price,
                    "stock": product.stock,
                    "description": product.description,
                    "new_id": cursor.var(int),
                })
                new_id = cursor.bindvars["new_id"].getvalue()[0]
                connection.commit()
                return {"message": "Product created", "product_id": new_id}
    except Exception as exc:
        raise HTTPException(status_code=503, detail=f"Could not create product: {exc}") from exc
