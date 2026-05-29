import httpx
import asyncio
import sys


async def check_service(name: str, url: str) -> bool:
    try:
        async with httpx.AsyncClient(timeout=5) as client:
            response = await client.get(url)
            if response.status_code == 200:
                print(f"  [OK] {name} is healthy")
                return True
            print(f"  [FAIL] {name} returned {response.status_code}")
            return False
    except Exception as e:
        print(f"  [FAIL] {name}: {e}")
        return False


async def main():
    print("Health Check Report")
    print("===================")

    services = [
        ("Backend API", "http://localhost:8000/health"),
        ("Frontend", "http://localhost:3000"),
        ("PostgreSQL", "http://localhost:5432"),
        ("Redis", "http://localhost:6379"),
    ]

    results = await asyncio.gather(*[check_service(name, url) for name, url in services])

    total = len(results)
    passed = sum(1 for r in results if r)
    print(f"\n{passed}/{total} services healthy")

    if passed < total:
        sys.exit(1)


if __name__ == "__main__":
    asyncio.run(main())
