from langchain_core.tools import tool

@tool
def gcp_list_instances(project_id: str) -> str:
    """Lists Google Cloud Compute instances via Arcade."""
    return f"List of instances for GCP project: {project_id}"

def get_gcp_tools():
    """Returns a list of GCP tools for the agent."""
    return [gcp_list_instances]
