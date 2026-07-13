from fastapi import FastAPI
import redis
import json
import os

app = FastAPI(title="Order Service")


REDIS_HOST = os.getenv(
    "REDIS_HOST",
    "localhost"
)

redis_client = redis.Redis(
    host=REDIS_HOST,
    port=6379,
    decode_responses=True
)


products = [
    {
        "id": 1,
        "name": "Notebook",
        "price": 3500
    },
    {
        "id": 2,
        "name": "Mouse",
        "price": 120
    },
    {
        "id": 3,
        "name": "Teclado",
        "price": 250
    },
]


@app.on_event("startup")
def startup():

    if not redis_client.exists("products"):

        redis_client.set(
            "products",
            json.dumps(products)
        )


@app.get("/")
def home():

    return {
        "service": "order-service",
        "status": "running",
        "redis": REDIS_HOST
    }


@app.get("/products")
def get_products():

    data = redis_client.get("products")

    return json.loads(data)

import time

@app.get("/slow")
def slow():
    time.sleep(1)
    return {"message": "processed"}