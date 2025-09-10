import requests
from bs4 import BeautifulSoup

def scrape_url_content(url: str) -> str:
    """
    Scrapes the main textual content from a given URL.

    Args:
        url: The URL to scrape.

    Returns:
        The cleaned text content of the page, or an empty string if scraping fails.
    """
    try:
        # Set a user-agent to mimic a browser and avoid being blocked
        headers = {
            'User-Agent': 'Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36'
        }
        
        response = requests.get(url, headers=headers, timeout=10)
        response.raise_for_status() # Will raise an HTTPError for bad responses

        soup = BeautifulSoup(response.content, 'lxml')

        # Remove script and style elements
        for script_or_style in soup(['script', 'style']):
            script_or_style.decompose()

        # A simple but effective way to get the main content text
        # We can make this more sophisticated later if needed
        text = soup.get_text(separator='\n', strip=True)
        
        return text

    except requests.exceptions.RequestException as e:
        print(f"Error scraping URL {url}: {e}")
        return "" # Return empty string on failure