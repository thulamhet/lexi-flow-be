# LexiFlow Backend

A standalone Python backend for LexiFlow. The Swift apps still sync through CloudKit.

## Run locally

Install uv, then run these commands from the repository root.

```sh
uv sync --locked
uv run uvicorn app.main:app --reload --host 127.0.0.1 --port 8000
```

Open [Swagger UI](http://127.0.0.1:8000/docs) or [read lesson 1](docs/01-fastapi.md). The lessons are written in Vietnamese.

## Testing

```sh
uv run pytest -q
```

While the server is running, use the Postman CLI to check it over HTTP.

```sh
postman collection run postman/health.postman_collection.json
```
