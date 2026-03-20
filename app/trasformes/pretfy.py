from bs4 import BeautifulSoup
import logging

logger = logging.getLogger(__name__)

def parse_html_to_text(html_content: str) -> list[str]:
    """
    Parses full HTML content, finds all 'gist-snippet' divs,
    extracts their td contents, and formats it as plain text.
    """
    soup = BeautifulSoup(html_content, "html.parser")
    snippets = soup.find_all("div", class_="gist-snippet")
    
    results = []
    for snippet in snippets:
        # Select all td elements with the requested classes
        tds = snippet.select("td.blob-code.blob-code-inner.js-file-line")
        
        snippet_text_parts = []
        for td in tds:
            # Extract plain text from td
            text = td.get_text(separator=" ", strip=True)
            if text:
                snippet_text_parts.append(text)
        
        # If we found any text for this snippet, concatenate and append
        if snippet_text_parts:
            results.append("\n".join(snippet_text_parts))
            
    return results
