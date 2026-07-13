from fastapi import FastAPI, HTTPException
import httpx
from tenacity import retry, stop_after_attempt, wait_fixed
import pybreaker

app = FastAPI(title="API Gateway")

ORDER_SERVICE_URL = "http://order-service:8000"

breaker = pybreaker.CircuitBreaker(
    fail_max=3,
    reset_timeout=20
)


@retry(
    stop=stop_after_attempt(3),
    wait=wait_fixed(1)
)
async def call_order_service():

    async with httpx.AsyncClient(timeout=2) as client:
        response = await client.get(
            f"{ORDER_SERVICE_URL}/products"
        )

        response.raise_for_status()

        return response.json()


@app.get("/")
def home():
    return {
        "service": "gateway",
        "status": "running"
    }


@app.get("/products")
async def products():

    try:
        result = await call_order_service()
        return result

    except Exception:
        raise HTTPException(
            status_code=503,
            detail="Order service unavailable"
        )

@app.get("/slow")
async def slow():

    async with httpx.AsyncClient(timeout=5) as client:
        response = await client.get(
            f"{ORDER_SERVICE_URL}/slow"
        )

        response.raise_for_status()

        return response.json()