# Documentation Finder MCP

An MCP (Model Context Protocol) server that searches the web for package documentation using SerpAPI and returns the content in a clean, readable format.

## Features

- 🔍 **Search Documentation**: Search for documentation about any package or library
- 📄 **Fetch Content**: Extract and clean documentation page content
- 🚀 **Combined Search & Fetch**: One-step tool to search and retrieve top result
- 📝 **Markdown Output**: Returns content in clean markdown format
- 🎯 **Smart Content Extraction**: Automatically identifies main content area

## Features

### Tools (Executable Actions)

Tools are functions that perform actions - searching the web and fetching documentation content.

### Prompts (Reusable Templates)

Prompts are pre-built templates that guide the LLM on how to use the documentation finder effectively for common tasks. These provide structured workflows for learning, troubleshooting, and comparing packages.

## Available Tools

### 1. `search_documentation`
Search for documentation about a package using Google Search.

**Parameters:**
- `package_name` (required): Name of the package/library
- `search_query` (optional): Additional search terms (e.g., "installation", "API reference")
- `num_results` (optional): Number of results to return (default: 5, max: 10)

**Example:**
```python
search_documentation("fastapi", "authentication tutorial", 5)
```

### 2. `fetch_documentation_content`
Fetch and extract content from a specific documentation URL.

**Parameters:**
- `url` (required): URL of the documentation page
- `max_length` (optional): Maximum content length in characters

**Example:**
```python
fetch_documentation_content("https://fastapi.tiangolo.com/tutorial/", 50000)
```

### 3. `search_and_fetch_documentation`
Convenience tool that searches and automatically fetches the top result.

**Parameters:**
- `package_name` (required): Name of the package/library
- `search_query` (optional): Additional search terms
- `max_content_length` (optional): Maximum content length (default: 50000)

**Example:**
```python
search_and_fetch_documentation("react", "hooks tutorial")
```

## Available Prompt

### `get_documentation`
A flexible prompt template to get documentation for any package.

**Parameters:**
- `package_name` (required): Name of the package/library
- `query` (optional): Specific topic, function, or question about the package

**Examples:**
```python
# General documentation
get_documentation("fastapi")

# Specific topic
get_documentation("fastapi", "authentication")

# Specific function
get_documentation("pandas", "DataFrame.merge")

# Troubleshooting
get_documentation("requests", "SSL certificate errors")
```

## Setup

### 1. Install Dependencies

```bash
uv sync
```

Or with pip:
```bash
pip install -e .
```

### 2. Get SerpAPI Key

1. Sign up for a free account at [https://serpapi.com/](https://serpapi.com/)
2. Get your API key from the dashboard
3. Set it as an environment variable:

```bash
export SERPAPI_KEY="your_api_key_here"
```

Or create a `.env` file:
```
SERPAPI_KEY=your_api_key_here

# Optional: Custom User-Agent
USER_AGENT=Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 (KHTML, like Gecko) Chrome/91.0.4472.124 Safari/537.36
```

### 3. Run the Server

```bash
python main.py
```

Or with uv:
```bash
uv run main.py
```

## Usage with MCP Client

Once the server is running, you can use it with any MCP-compatible client (like Claude Desktop).

### Example Configuration for Claude Desktop

Add to your Claude Desktop config (`~/Library/Application Support/Claude/claude_desktop_config.json` on macOS):

**Option 1: Command-based (Auto-start server)**
```json
{
  "mcpServers": {
    "documentation-finder": {
      "command": "uv",
      "args": [
        "--directory",
        "/Users/krypton/PycharmProjects/Documentation-Finder-MCP",
        "run",
        "main.py"
      ],
      "env": {
        "SERPAPI_KEY": "your_api_key_here"
      }
    }
  }
}
```

**Option 2: Direct HTTP connection**

First, start the server manually:
```bash
uv run main.py
```

Then configure Claude Desktop to connect to the running server:
```json
{
  "mcpServers": {
    "documentation-finder": {
      "url": "http://localhost:8000/sse"
    }
  }
}
```

## Example Usage

Once connected to an MCP client, you can:

### Using Tools Directly
- "Search for React hooks documentation"
- "Find the latest FastAPI authentication documentation"
- "Fetch documentation from https://docs.python.org/3/library/asyncio.html"

### Using the Prompt
- Use the `get_documentation` prompt to learn about any package
- Add a specific query to focus on particular topics, functions, or issues
- The prompt guides the AI to use the documentation tools effectively

## How It Works

1. **Search**: Uses SerpAPI (Google Search) to find relevant documentation pages
2. **Fetch**: Downloads the HTML content from documentation URLs
3. **Extract**: Uses BeautifulSoup to identify and extract main content areas
4. **Clean**: Removes navigation, footers, and other non-content elements
5. **Convert**: Transforms HTML to clean markdown using html2text
6. **Return**: Provides formatted, readable documentation content

## Notes

- SerpAPI free tier includes 100 searches per month
- The server intelligently extracts main content from documentation pages
- Content is returned in markdown format for better readability
- Automatic timeout handling (30 seconds per request)
- User-agent spoofing to ensure compatibility with most sites

## License

MIT

