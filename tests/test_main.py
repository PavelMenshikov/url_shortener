import pytest
from httpx import AsyncClient
from app.main import app

@pytest.mark.asyncio
async def test_api_flow():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        payload = {"url": "https://python.org"}
        post_res = await ac.post("/shorten", json=payload)
        assert post_res.status_code == 201
        short_url = post_res.json()["short_url"]
        short_id = short_url.split("/")[-1]

        stats_res = await ac.get(f"/stats/{short_id}")
        assert stats_res.json()["visits_count"] == 0

        red_res = await ac.get(f"/{short_id}", follow_redirects=False)
        assert red_res.status_code == 307

@pytest.mark.asyncio
async def test_404():
    async with AsyncClient(app=app, base_url="http://test") as ac:
        res = await ac.get("/stats/non-existent-id")
        assert res.status_code == 404