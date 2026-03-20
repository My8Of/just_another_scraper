import httpx
import os
import asyncio
from app.utils.logger import ColorLogger

logger = ColorLogger()

async def fetch_gists(max_pages: int = 1) -> list[str]:
    """
    Fetches snippets from github gist discover page.
    max_pages controls how many pages to fetch.
    Returns a list of HTML strings strings for each page.
    """
    base_url = "https://gist.github.com/discover"
    
    async with httpx.AsyncClient() as client:
        tasks = []
        for page in range(1, max_pages + 1):
            params = {
                "direction": "desc",
                "page": page,
                "sort": "updated"
            }
            headers = {
                "User-Agent": "Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/120.0.0.0 Safari/537.36"
            }
            logger.info(f"Queueing fetch for page {page}")
            tasks.append(client.get(base_url, params=params, headers=headers))            
        responses = await asyncio.gather(*tasks)
        
        htmls = []
        for response in responses:
            try:
                response.raise_for_status()
                htmls.append(response.text)
                logger.debug(f"Response: {response.text}")
                logger.info(f"Successfully fetched page from URL: {response.url}")
            except httpx.HTTPStatusError as e:
                logger.error(f"Failed to fetch page: {e}")
                
        return htmls
