from typing import Literal

from fastapi import FastAPI
from pydantic import BaseModel

app = FastAPI(title="LexiFlow API", version="0.1.0")


class HealthResponse(BaseModel):
    status: Literal["ok"]


@app.get("/health", tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/hello")
def hello() -> dict[str, str]:
    return {"message": "Hello, LexiFlow!"}


@app.get("/hello/{name}")
def hello_name(name: str) -> dict[str, str]:
    return {"message": f"Hello, {name}!"}
