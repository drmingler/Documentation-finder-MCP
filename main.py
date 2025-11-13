import os
from typing import Optional
import requests
from bs4 import BeautifulSoup
import html2text
from serpapi import GoogleSearch
from fastmcp import FastMCP
from dotenv import load_dotenv

# Initialize FastMCP server
mcp = FastMCP("Documentation Finder")


load_dotenv(".env")
h2t = html2text.HTML2Text()
h2t.ignore_links = False
h2t.ignore_images = True
h2t.ignore_emphasis = False
api_key = os.getenv('SERPAPI_KEY')
user_agent = os.getenv('USER_AGENT', '')


def clean_documentation_content(html_content: str, url: str) -> str:
    """
    Extract and clean documentation content from HTML.

    Args:
        html_content: Raw HTML content
        url: URL of the page (for context)

    Returns:
        Cleaned markdown-formatted text
    """
    soup = BeautifulSoup(html_content, 'html.parser')

    for element in soup.find_all(['script', 'style', 'nav', 'footer', 'header', 'aside']):
        element.decompose()

    main_content = None
    content_selectors = [
        'main',
        'article',
        '[role="main"]',
        '.documentation',
        '.docs',
        '.content',
        '#content',
        '.main-content',
        '#main-content',
    ]

    for selector in content_selectors:
        main_content = soup.select_one(selector)
        if main_content:
            break

    if not main_content:
        main_content = soup.find('body')

    if not main_content:
        main_content = soup

    markdown_content = h2t.handle(str(main_content))
    result = f"# Documentation from: {url}\n\n{markdown_content}"

    return result.strip()


@mcp.tool()
def search_documentation(package_name: str, search_query: Optional[str] = None, num_results: int = 5) -> str:
    """
    Search for documentation about a package using Google Search.

    Args:
        package_name: Name of the package/library to search documentation for
        search_query: Optional additional search terms (e.g., "installation", "API reference")
        num_results: Number of search results to return (default: 5, max: 10)

    Returns:
        JSON string with search results including titles, URLs, and snippets
    """

    if search_query:
        query = f"{package_name} documentation {search_query}"
    else:
        query = f"{package_name} official documentation"

    num_results = min(max(1, num_results), 10)
    try:
        search = GoogleSearch({"q": query, "api_key": api_key, "num": num_results})

        results = search.get_dict()
        organic_results = results.get("organic_results", [])
        if not organic_results:
            return f"No results found for '{query}'"

        formatted_results = []
        for idx, result in enumerate(organic_results[:num_results], 1):
            formatted_results.append(
                {
                    "rank": idx,
                    "title": result.get("title", "No title"),
                    "url": result.get("link", ""),
                    "snippet": result.get("snippet", "No description available"),
                }
            )

        # Create readable output
        output = f"Found {len(formatted_results)} documentation results for '{package_name}':\n\n"
        for res in formatted_results:
            output += f"{res['rank']}. {res['title']}\n"
            output += f"   URL: {res['url']}\n"
            output += f"   {res['snippet']}\n\n"

        return output

    except Exception as e:
        return f"Error performing search: {str(e)}"


def _fetch_documentation_content_impl(url: str, max_length: Optional[int] = None) -> str:
    """
    Internal implementation to fetch and extract content from a documentation page.

    Args:
        url: URL of the documentation page to fetch
        max_length: Optional maximum length of content to return (in characters)

    Returns:
        Cleaned and formatted documentation content in markdown
    """
    headers = {'User-Agent': user_agent}
    response = requests.get(url, headers=headers, timeout=30)
    response.raise_for_status()

    content = clean_documentation_content(response.text, url)

    if max_length and len(content) > max_length:
        content = content[:max_length] + f"\n\n... (Content truncated at {max_length} characters)"

    return content


@mcp.tool()
def fetch_documentation_content(url: str, max_length: Optional[int] = None) -> str:
    """
    Fetch and extract the content from a documentation page.

    Args:
        url: URL of the documentation page to fetch
        max_length: Optional maximum length of content to return (in characters)

    Returns:
        Cleaned and formatted documentation content in markdown
    """
    return _fetch_documentation_content_impl(url, max_length)


@mcp.tool()
def search_and_fetch_documentation(
    package_name: str, search_query: Optional[str] = None, max_content_length: Optional[int] = 50000
) -> str:
    """
    Search for documentation and automatically fetch the top result's content.
    This is a convenience tool that combines search_documentation and fetch_documentation_content.

    Args:
        package_name: Name of the package/library to search documentation for
        search_query: Optional additional search terms (e.g., "installation", "API reference")
        max_content_length: Maximum length of content to return (default: 50000 characters)

    Returns:
        The content of the top documentation result
    """
    if search_query:
        query = f"{package_name} documentation {search_query}"
    else:
        query = f"{package_name} official documentation"

    try:
        search = GoogleSearch({"q": query, "api_key": api_key, "num": 1})

        results = search.get_dict()
        organic_results = results.get("organic_results", [])
        if not organic_results:
            return f"No results found for '{query}'"

        top_result = organic_results[0]
        url = top_result.get("link", "")
        title = top_result.get("title", "")

        if not url:
            return "Error: No URL found in search results"

        result = f"Top result: {title}\n\n"
        result += _fetch_documentation_content_impl(url, max_content_length)
        return result

    except Exception as e:
        return f"Error: {str(e)}"


@mcp.prompt()
def get_documentation(package_name: str, query: Optional[str] = None) -> str:
    """
    Get comprehensive documentation for any package with optional specific query.

    Args:
        package_name: Name of the package/library to get documentation for
        query: Optional specific topic, function, or question about the package
    """
    if query:
        return f"""Please help me find documentation about {package_name} related to: {query}

Use the search_and_fetch_documentation tool to:
1. Search for {package_name} documentation about "{query}"
2. Fetch and present the relevant content
3. Summarize the key points and provide examples if available

Focus on providing accurate, up-to-date information from the official documentation."""
    else:
        return f"""Please help me learn about {package_name}.

Use the search_and_fetch_documentation tool to:
1. Find the official {package_name} documentation
2. Fetch the main documentation page or getting started guide
3. Provide an overview including:
   - What {package_name} is and its main use cases
   - Installation instructions
   - Basic usage examples
   - Links to key resources

Focus on providing accurate, up-to-date information from the official documentation."""


if __name__ == "__main__":
    mcp.run(transport="sse", port=8000)
