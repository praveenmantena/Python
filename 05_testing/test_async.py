"""Async testing examples with pytest-asyncio."""
import asyncio
from unittest.mock import AsyncMock, MagicMock, patch

import pytest


# --- Simple async tests ---

@pytest.mark.asyncio
async def test_simple_async():
    async def fetch_data():
        await asyncio.sleep(0)
        return {"status": "ok"}

    result = await fetch_data()
    assert result["status"] == "ok"


@pytest.mark.asyncio
async def test_gather():
    async def task(n):
        await asyncio.sleep(0)
        return n * 2

    results = await asyncio.gather(task(1), task(2), task(3))
    assert results == [2, 4, 6]


# --- Async fixture ---

@pytest.fixture
async def async_client():
    """Simulate an async HTTP client."""
    class FakeClient:
        async def get(self, url: str) -> dict:
            return {"url": url, "status": 200}

        async def close(self):
            pass

    client = FakeClient()
    yield client
    await client.close()


@pytest.mark.asyncio
async def test_with_async_fixture(async_client):
    response = await async_client.get("/api/users")
    assert response["status"] == 200


# --- Mocking async functions ---

@pytest.mark.asyncio
async def test_mock_async_function():
    mock_db = AsyncMock()
    mock_db.fetch_user.return_value = {"id": 1, "name": "Alice"}

    result = await mock_db.fetch_user(1)
    assert result["name"] == "Alice"
    mock_db.fetch_user.assert_awaited_once_with(1)


@pytest.mark.asyncio
async def test_mock_async_side_effect():
    mock_service = AsyncMock()
    mock_service.process.side_effect = [
        {"result": "first"},
        {"result": "second"},
        ValueError("service error"),
    ]

    assert (await mock_service.process())["result"] == "first"
    assert (await mock_service.process())["result"] == "second"
    with pytest.raises(ValueError):
        await mock_service.process()


# --- Async context manager mock ---

@pytest.mark.asyncio
async def test_async_context_manager():
    mock_conn = AsyncMock()
    mock_conn.__aenter__.return_value = mock_conn
    mock_conn.__aexit__.return_value = False
    mock_conn.execute.return_value = [{"id": 1}]

    async with mock_conn as conn:
        rows = await conn.execute("SELECT 1")
    assert rows == [{"id": 1}]


# --- Patching async methods ---

class UserService:
    async def get_user(self, user_id: int) -> dict:
        raise NotImplementedError("real implementation")

    async def create_user(self, name: str) -> dict:
        user = await self.get_user(1)  # reuses get_user
        return {"id": 99, "name": name}


@pytest.mark.asyncio
async def test_patch_async_method():
    service = UserService()
    with patch.object(service, "get_user", new=AsyncMock(return_value={"id": 1})):
        result = await service.create_user("Bob")
    assert result["name"] == "Bob"


# --- Async generator testing ---

@pytest.mark.asyncio
async def test_async_generator():
    async def paginate(items, page_size=2):
        for i in range(0, len(items), page_size):
            await asyncio.sleep(0)
            yield items[i : i + page_size]

    pages = []
    async for page in paginate([1, 2, 3, 4, 5]):
        pages.append(page)

    assert pages == [[1, 2], [3, 4], [5]]


# --- Timeout testing ---

@pytest.mark.asyncio
async def test_asyncio_timeout():
    async def slow_operation():
        await asyncio.sleep(10)

    with pytest.raises(asyncio.TimeoutError):
        async with asyncio.timeout(0.01):
            await slow_operation()


# --- Concurrent task testing ---

@pytest.mark.asyncio
async def test_concurrent_tasks():
    results = []

    async def worker(n):
        await asyncio.sleep(0)
        results.append(n)

    tasks = [asyncio.create_task(worker(i)) for i in range(5)]
    await asyncio.gather(*tasks)

    assert sorted(results) == [0, 1, 2, 3, 4]
