import httpx
import pytest

from app.main import app

HELLO = {"id": 1, "term": "hello", "meaning": "xin chào"}
RESILIENT = {"id": 2, "term": "resilient", "meaning": "kiên cường"}


@pytest.fixture
async def client():
    transport = httpx.ASGITransport(app=app)
    async with httpx.AsyncClient(transport=transport, base_url="http://test") as client:
        yield client


@pytest.mark.anyio
async def test_get_word(client):
    response = await client.get("/words/1")
    assert response.status_code == 200
    assert response.json() == HELLO


@pytest.mark.anyio
async def test_get_word_not_found(client):
    response = await client.get("/words/99")
    assert response.status_code == 404
    assert response.json() == {"detail": "Word not found"}


@pytest.mark.anyio
async def test_get_word_rejects_non_integer_id(client):
    response = await client.get("/words/abc")
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["path", "word_id"]


@pytest.mark.anyio
async def test_list_words(client):
    response = await client.get("/words")
    assert response.status_code == 200
    assert response.json() == [HELLO, RESILIENT]


@pytest.mark.anyio
async def test_list_words_filters_case_insensitively(client):
    response = await client.get("/words", params={"keyword": "HEL"})
    assert response.json() == [HELLO]


@pytest.mark.anyio
async def test_list_words_returns_empty_list_when_nothing_matches(client):
    response = await client.get("/words", params={"keyword": "xyz"})
    assert response.status_code == 200
    assert response.json() == []


@pytest.mark.anyio
async def test_list_words_paginates(client):
    response = await client.get("/words", params={"limit": 1, "offset": 1})
    assert response.json() == [RESILIENT]


@pytest.mark.anyio
@pytest.mark.parametrize(
    ("params", "field"),
    [
        ({"keyword": ""}, "keyword"),
        ({"limit": 0}, "limit"),
        ({"limit": 101}, "limit"),
        ({"offset": -1}, "offset"),
    ],
)
async def test_list_words_rejects_invalid_query(client, params, field):
    response = await client.get("/words", params=params)
    assert response.status_code == 422
    assert response.json()["detail"][0]["loc"] == ["query", field]
