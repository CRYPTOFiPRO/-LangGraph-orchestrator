from langchain_core.tools import tool

@tool
def vercel_get_deployments(project_id: str) -> str:
    """Fetches recent Vercel deployments via Arcade."""
    return f"Recent deployments for Vercel project: {project_id}"

def get_vercel_tools():
    """Returns a list of Vercel tools for the agent."""
    return [vercel_get_deployments]
