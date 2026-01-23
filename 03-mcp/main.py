from fastmcp import FastMCP
import requests
from urllib.parse import urlparse

mcp = FastMCP("Demo 🚀")

def _scrape_page_content(url: str) -> str:
    """Internal function to scrape web page content using r.jina.ai service
    
    Args:
        url: The URL of the page to scrape
        
    Returns:
        The page content formatted as markdown, or error message starting with "Error:"
    """
    try:
        # Validate URL format
        parsed_url = urlparse(url)
        if not parsed_url.scheme:
            # Add https:// if no scheme is provided
            url = f"https://{url}"
        elif parsed_url.scheme not in ['http', 'https']:
            return f"Error: Invalid URL scheme. Only http and https are supported."
        
        # Construct the jina.ai URL
        jina_url = f"https://r.jina.ai/{url}"
        
        # Make the request
        response = requests.get(jina_url, timeout=30)
        response.raise_for_status()
        
        return response.text
        
    except requests.exceptions.Timeout:
        return f"Error: Request timed out after 30 seconds for URL: {url}"
    except requests.exceptions.ConnectionError:
        return f"Error: Failed to connect to {url}. Please check the URL and your internet connection."
    except requests.exceptions.HTTPError as e:
        return f"Error: HTTP {e.response.status_code} - {e.response.reason} for URL: {url}"
    except requests.exceptions.RequestException as e:
        return f"Error: Request failed for URL {url}. Details: {str(e)}"
    except Exception as e:
        return f"Error: Unexpected error occurred: {str(e)}"

@mcp.tool
def add(a: int, b: int) -> int:
    """Add two numbers"""
    return a + b

@mcp.tool
def scrape_page_markdown(url: str) -> str:
    """Scrape any web page and return its content in markdown format using r.jina.ai service
    
    Args:
        url: The URL of the page to scrape (e.g., 'https://datatalks.club')
        
    Returns:
        The page content formatted as markdown
    """
    return _scrape_page_content(url)

@mcp.tool
def count_webpage_characters(url: str) -> dict:
    """Scrape a web page and count the number of characters in its content
    
    Args:
        url: The URL of the page to scrape (e.g., 'https://datatalks.club')
        
    Returns:
        A dictionary with character count information including:
        - total_characters: Total number of characters
        - characters_no_spaces: Characters excluding spaces
        - url: The URL that was scraped
        - success: Whether the operation was successful
    """
    # Reuse the existing scraping function
    content = _scrape_page_content(url)
    
    # Check if scraping failed
    if content.startswith("Error:"):
        return {
            "url": url,
            "success": False,
            "error": content,
            "total_characters": 0,
            "characters_no_spaces": 0
        }
    
    # Count characters
    total_chars = len(content)
    chars_no_spaces = len(content.replace(" ", "").replace("\t", "").replace("\n", ""))
    
    return {
        "url": url,
        "success": True,
        "total_characters": total_chars,
        "characters_no_spaces": chars_no_spaces,
        "content_preview": content[:200] + "..." if len(content) > 200 else content
    }

@mcp.tool
def count_word_occurrences(url: str, word: str) -> dict:
    """Scrape a web page and count how many times a specific word appears
    
    Args:
        url: The URL of the page to scrape (e.g., 'https://datatalks.club')
        word: The word to count (case-insensitive)
        
    Returns:
        A dictionary with word count information including:
        - word: The word that was searched for
        - count: Number of times the word appears
        - url: The URL that was scraped
        - success: Whether the operation was successful
    """
    # Get the page content
    content = _scrape_page_content(url)
    
    # Check if scraping failed
    if content.startswith("Error:"):
        return {
            "url": url,
            "word": word,
            "success": False,
            "error": content,
            "count": 0
        }
    
    # Count word occurrences (case-insensitive)
    import re
    word_pattern = r'\b' + re.escape(word.lower()) + r'\b'
    matches = re.findall(word_pattern, content.lower())
    count = len(matches)
    
    return {
        "url": url,
        "word": word,
        "success": True,
        "count": count,
        "content_length": len(content),
        "content_preview": content[:200] + "..." if len(content) > 200 else content
    }

if __name__ == "__main__":
    mcp.run()