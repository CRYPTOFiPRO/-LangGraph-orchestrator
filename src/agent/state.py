import operator
from typing import TypedDict, Annotated, List, Any
from langgraph.graph.message import add_messages
from langchain_core.messages import BaseMessage

class AgentState(TypedDict):
    """
    Defines the state of the orchestrator agent for the Kaizen Framework.
    Tracks the entire lifecycle of a task from C-Suite to Execution and back.
    """
    messages: Annotated[list[BaseMessage], add_messages]
    
    # Task Tracking
    task_description: str
    
    # Thinkers Layer (Strategy)
    thinker_plan: str
    research_notes: str
    critic_flaws: str
    
    # Executors Layer (Execution & Kaizen)
    execution_notes: str
    kaizen_improvements: str
    microscopic_qa_report: str
    
    # Point System & Routing
    points: int
    status: str # 'planning', 'executing', 'reviewing', 'approved', 'rejected'
    feedback: str
