from __future__ import annotations

import asyncio

from httpx import ASGITransport, AsyncClient

from app.main import app


async def main() -> int:
    transport = ASGITransport(app=app)
    async with AsyncClient(transport=transport, base_url="http://test") as client:
        resp = await client.get("/api/v1/health")
    if resp.status_code == 200:
        print("health-check: OK")
        return 0
    print(f"health-check: FAIL ({resp.status_code})")
    return 1


if __name__ == "__main__":
    raise SystemExit(asyncio.run(main()))
