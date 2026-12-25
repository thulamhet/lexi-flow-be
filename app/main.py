from typing import Literal

from fastapi import FastAPI, HTTPException
from pydantic import BaseModel

app = FastAPI(title="LexiFlow API", version="0.1.0")

WORDS = {
    1: {"term": "hello", "meaning": "xin chào"},
    2: {"term": "resilient", "meaning": "kiên cường"},
}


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


@app.get("/words/{word_id}")
def get_word(word_id: int) -> dict[str, str]:
    word = WORDS.get(word_id)
    if word is None:
        raise HTTPException(status_code=404, detail="Word not found")
    return word
