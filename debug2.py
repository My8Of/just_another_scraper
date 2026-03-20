import asyncio
import httpx
from bs4 import BeautifulSoup
async def f():
    async with httpx.AsyncClient() as client:
        r = await client.get("https://gist.github.com/discover?direction=desc&page=2&sort=updated", headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        print("Count in text:", r.text.count("tbody"))
        soup = BeautifulSoup(r.text, "lxml") if "lxml" in str(BeautifulSoup) else BeautifulSoup(r.text, "html.parser")
        print("Found with soup:", len(soup.find_all("tbody")))
asyncio.run(f())
