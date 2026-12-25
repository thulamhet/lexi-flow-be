from threading import Lock
from typing import Annotated, Literal

from fastapi import FastAPI, HTTPException, Query, Response, status
from pydantic import BaseModel, ConfigDict, StringConstraints

app = FastAPI(title="LexiFlow API", version="0.1.0")


class HealthResponse(BaseModel):
    status: Literal["ok"]


WordText = Annotated[str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)]


class WordCreate(BaseModel):
    model_config = ConfigDict(extra="forbid")

    term: WordText
    meaning: WordText


class Word(BaseModel):
    id: int
    term: str
    meaning: str


WORDS: dict[int, Word] = {
    1: Word(id=1, term="hello", meaning="xin chào"),
    2: Word(id=2, term="resilient", meaning="kiên cường"),
}
WORDS_LOCK = Lock()


@app.get("/health", tags=["system"])
def health() -> HealthResponse:
    return HealthResponse(status="ok")


@app.get("/hello")
def hello() -> dict[str, str]:
    return {"message": "Hello, LexiFlow!"}


@app.get("/hello/{name}")
def hello_name(name: str) -> dict[str, str]:
    return {"message": f"Hello, {name}!"}


@app.get("/words", tags=["words"])
def list_words(
    keyword: Annotated[str | None, Query(min_length=1, max_length=50)] = None,
    limit: Annotated[int, Query(ge=1, le=100)] = 20,
    offset: Annotated[int, Query(ge=0)] = 0,
) -> list[Word]:
    words = list(WORDS.values())
    if keyword is not None:
        needle = keyword.casefold()
        words = [word for word in words if needle in word.term.casefold()]
    return words[offset : offset + limit]


@app.get("/words/{word_id}", tags=["words"])
def get_word(word_id: int) -> Word:
    word = WORDS.get(word_id)
    if word is None:
        raise HTTPException(status_code=404, detail="Word not found")
    return word


@app.post("/words", status_code=status.HTTP_201_CREATED, tags=["words"])
def create_word(payload: WordCreate, response: Response) -> Word:
    with WORDS_LOCK:
        word_id = max(WORDS, default=0) + 1
        word = Word(id=word_id, **payload.model_dump())
        WORDS[word_id] = word
    response.headers["Location"] = f"/words/{word_id}"
    return word
