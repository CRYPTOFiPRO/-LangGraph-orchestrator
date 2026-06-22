from langchain_core.tools import tool

@tool
def firebase_get_rules(project_id: str) -> str:
    """Fetches Firebase Security Rules for a project via Arcade."""
    return f"Security rules for Firebase project: {project_id}"

def get_firebase_tools():
    """Returns a list of Firebase tools for the agent."""
    return [firebase_get_rules]
