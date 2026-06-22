from typing import TypedDict, Annotated, List, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    Defines the state of the orchestrator agent.
    This acts as the memory holding the conversation history and intermediate steps.
    """
    # The 'messages' key will hold the conversation and tool calls.
    # The `add_messages` function ensures new messages are appended, not overwritten.
    messages: Annotated[list[BaseMessage], add_messages]
    
    # We can add custom fields here in the future if we need to track specific 
    # tasks or founder approvals explicitly.
    # pending_approval: bool
    # current_task_id: str
