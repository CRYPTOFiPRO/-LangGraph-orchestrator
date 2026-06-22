from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_openai import ChatOpenAI
from langchain_core.messages import HumanMessage

from .state import AgentState
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all modular tools
from tools.github_tools import get_github_tools
from tools.clickup_tools import get_clickup_tools
from tools.research_tools import get_research_tools
from tools.gcp_tools import get_gcp_tools
from tools.firebase_tools import get_firebase_tools
from tools.vercel_tools import get_vercel_tools

def build_graph():
    """
    Builds and returns the LangGraph for the Orchestrator Agent.
    """
    workflow = StateGraph(AgentState)
    
    # 1. Gather all tools
    all_tools = (
        get_github_tools() +
        get_clickup_tools() +
        get_research_tools() +
        get_gcp_tools() +
        get_firebase_tools() +
        get_vercel_tools()
    )
    
    # 2. Initialize the LLM (Dimagh) and bind tools
    llm = ChatOpenAI(model="gpt-4o")
    llm_with_tools = llm.bind_tools(all_tools)
    
    # 3. Define the reasoning node (Sochna)
    def call_model(state: AgentState):
        messages = state["messages"]
        response = llm_with_tools.invoke(messages)
        return {"messages": [response]}
        
    # 4. Define the Human Approval node (Aapki ijazat)
    def human_approval(state: AgentState):
        # This node acts as an interrupt point.
        # In LangGraph, we handle this via breakpoints when compiling.
        pass
    
    # 5. Add Nodes
    workflow.add_node("agent", call_model)
    workflow.add_node("action", ToolNode(all_tools))
    # workflow.add_node("human", human_approval) # To be implemented via breakpoints
    
    # 6. Add Edges (Routing Logic)
    workflow.add_edge(START, "agent")
    
    # If the agent decides to use a tool, go to 'action'. If finished, go to END.
    workflow.add_conditional_edges(
        "agent",
        tools_condition,
        {"tools": "action", END: END}
    )
    
    # After a tool runs, go back to the agent to evaluate the result
    workflow.add_edge("action", "agent")
    
    # Compile the graph
    # We set an interrupt before the action node for human-in-the-loop
    return workflow.compile(interrupt_before=["action"])

graph = build_graph()
