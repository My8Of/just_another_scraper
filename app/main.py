import asyncio
import os
import logging
from concurrent.futures import ThreadPoolExecutor

from app.crawlers.api_call import fetch_gists
from app.trasformes.pretfy import parse_html_to_text
from app.trasformes.process_results import process_results
logging.basicConfig(level=logging.INFO)
logger = logging.getLogger(__name__)

async def process_html(html_content: str, out_list: list):
    """
    Runs the synchronous parser in a separate thread,
    so it doesn't block the async event loop.
    """
    logger.info("Parsing HTML content...")
    # Using asyncio.to_thread to prevent blocking the event loop
    parsed_snippets = await asyncio.to_thread(parse_html_to_text, html_content)
    if parsed_snippets:
        out_list.extend(parsed_snippets)
    logger.info(f"Finished parsing HTML content, found {len(parsed_snippets)} elements.")

async def main():
    pages = int(os.environ.get("PAGES_TO_FETCH", "1"))
    logger.info(f"Starting crawler for {pages} page(s).")
    
    # We fetch all pages up to PAGES_TO_FETCH using the async API
    # As soon as it returns all htmls, we parse them concurrently without blocking
    # Alternatively we can fetch one by one and parse them as they come
    # The requirement is: "chamdas devem ser async e nao deve aguardar pretfy"
    
    html_pages = await fetch_gists(max_pages=pages)
    
    all_results = []
    # Spin up parsing tasks concurrently
    parse_tasks = [
        asyncio.create_task(process_html(html, all_results))
        for html in html_pages
    ]
    
    # Wait for all parsing to finish
    await asyncio.gather(*parse_tasks)
    
    # Save the aggregated results
    output_path = os.path.join(os.path.dirname(__file__), "jsons", "resultado.txt")
    os.makedirs(os.path.dirname(output_path), exist_ok=True)
    
    with open(output_path, "w", encoding="utf-8") as f:
        separator = "\n#####################################\n"
        f.write(separator.join(all_results))
        
    logger.info(f"Saved {len(all_results)} total snippets to {output_path}")
    logger.info("Processing textual results into JSON structures...")
    process_results()
    logger.info("JSON processing completed successfully.")

if __name__ == "__main__":
    asyncio.run(main())
