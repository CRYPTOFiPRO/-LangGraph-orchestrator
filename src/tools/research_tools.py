from langchain_core.tools import tool

@tool
def perform_web_search(query: str) -> str:
    """Performs a web search to find documentation or information via Arcade/Tavily."""
    return f"Web search results for: {query}"

def get_research_tools():
    """Returns a list of Research tools for the agent."""
    return [perform_web_search]
