from langchain_core.tools import tool

@tool
def github_create_issue(title: str, description: str, repo: str) -> str:
    """Creates a new issue in a GitHub repository via Arcade."""
    return f"Created issue '{title}' in {repo}"

@tool
def github_get_pr(repo: str, pr_number: int) -> str:
    """Fetches details of a Pull Request from GitHub via Arcade."""
    return f"Details for PR #{pr_number} in {repo}"

def get_github_tools():
    """Returns a list of GitHub tools for the agent."""
    return [github_create_issue, github_get_pr]
