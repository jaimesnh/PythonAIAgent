import os
import requests
from datetime import datetime
from langchain_core.tools import tool
import warnings
with warnings.catch_warnings():
    warnings.simplefilter("ignore")
    from duckduckgo_search import DDGS


# --- Utilities ---
def _get_current_timestamp() -> str:
    return datetime.now().strftime("%Y-%m-%d %H:%M:%S")

def _normalize_filename(filename: str | None) -> str:
    name = (filename or "architecture_output.txt").strip()
    if not name.lower().endswith(".txt"):
        name += ".txt"
    return os.path.join(os.getcwd(), name)

# --- Tools ---

@tool
def save_technical_report(content: str, filename: str = "architecture_output.txt") -> str:
    """Saves technical content to a local text file."""
    try:
        fname = _normalize_filename(filename)
        timestamp = _get_current_timestamp()
        formatted_entry = (
            f"\n{'='*40}\nDATE: {timestamp}\n{'-'*40}\n{content}\n{'='*40}\n"
        )
        with open(fname, "a", encoding="utf-8") as f:
            f.write(formatted_entry)
        return f"Report saved in: {os.path.basename(fname)}"
    except Exception as e:
        return f"Error saving: {str(e)}"

@tool
def search_wikipedia_architecture(query: str) -> str:
    """Searches for theoretical concepts in Wikipedia (Spanish)."""
    try:
        # Use manual requests to avoid broken wrapper dependencies
        resp = requests.get(
            "https://es.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "list": "search",
                "srsearch": f"{query} software",
                "format": "json",
                "utf8": 1
            },
            timeout=5
        ).json()

        if not resp.get("query", {}).get("search"):
            return f"Nothing found in Wikipedia for: {query}"

        title = resp["query"]["search"][0]["title"]

        # Second call for the content
        content_resp = requests.get(
            "https://es.wikipedia.org/w/api.php",
            params={
                "action": "query",
                "prop": "extracts",
                "exintro": True,
                "explaintext": True,
                "titles": title,
                "format": "json"
            },
            timeout=5
        ).json()

        pages = content_resp["query"]["pages"]
        page_id = next(iter(pages))
        extract = pages[page_id].get("extract", "No summary.")

        return f"Source: Wikipedia\nTitle: {title}\nSummary: {extract}"
    except Exception as e:
        return f"Wikipedia error: {e}"

def _perform_search(query: str) -> str:
    """Helper function to search without using the LangChain wrapper and without warnings."""
    try:
        # Use a context manager to silence the "renamed package" warning
        with warnings.catch_warnings():
            warnings.simplefilter("ignore") # Silence all alerts in this block
            # Import here so the warning is triggered inside the silence
            from duckduckgo_search import DDGS 

            results = DDGS().text(query, max_results=3)

        if not results:
            return "No results found."

        # Format
        return "\n\n".join([f"- {r['title']}: {r['body']} ({r['href']})" for r in results])

    except Exception as e:
        return f"Web search error: {str(e)}"

@tool
def search_refactoring_guru(pattern_name: str) -> str:
    """Searches for technical information on refactoring.guru."""
    return _perform_search(f"site:refactoring.guru/en {pattern_name} design pattern")

@tool
def search_general_tech(query: str) -> str:
    """General web search about architecture."""
    return _perform_search(f"{query} software architecture")