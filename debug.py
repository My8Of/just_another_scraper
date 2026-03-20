import asyncio
import httpx
from bs4 import BeautifulSoup

async def f():
    async with httpx.AsyncClient() as client:
        r = await client.get("https://gist.github.com/discover?direction=desc&page=1&sort=updated", headers={"User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64)"})
        soup = BeautifulSoup(r.text, "html.parser")
        snippets = soup.find_all("div", class_="gist-snippet")
        for snip in snippets[:1]:
           print(snip.prettify()[:1000])

asyncio.run(f())
