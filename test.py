import asyncio
import httpx


async def test():
    url = "https://encrypted-tbn0.gstatic.com/images?q=tbn:ANd9GcQvQNqv5h3qkn_3Ihqgky1dItDqzBPDHFwDUIwS5rxj5g&s=10"
    async with httpx.AsyncClient() as client:
        tasks = [
            client.get("http://localhost:8000/analyze_img", params={"url": url})
            for _ in range(30)
        ]
        responses = await asyncio.gather(*tasks)
        print(f"Wysłano {len(responses)} zapytań, statusy: {responses[0].status_code}")


asyncio.run(test())
