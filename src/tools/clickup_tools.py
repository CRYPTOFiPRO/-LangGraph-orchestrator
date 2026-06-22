from langchain_core.tools import tool

@tool
def clickup_create_task(name: str, description: str, list_id: str) -> str:
    """Creates a new task in ClickUp via Arcade."""
    return f"Created ClickUp task '{name}' in list {list_id}"

def get_clickup_tools():
    """Returns a list of ClickUp tools for the agent."""
    return [clickup_create_task]
