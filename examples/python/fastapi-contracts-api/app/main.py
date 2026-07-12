from fastapi import FastAPI

from app.routing import router

app = FastAPI(
    title="DEAD Simple Contracts API",
    version="0.1.0",
    description="A contract-management API arranged with DEAD Simple modules.",
)
app.include_router(router)


@app.get("/health", tags=["system"])
def health() -> dict[str, str]:
    return {"status": "ok"}
