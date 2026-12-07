import sqlite3
from typing import Literal
from langgraph.graph import StateGraph, START, END
from langgraph.prebuilt import ToolNode, tools_condition
from langchain_google_genai import ChatGoogleGenerativeAI
from langchain_core.messages import HumanMessage, SystemMessage, AIMessage

from src.agent.state import AgentState
import sys
import os
sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

# Import all modular tools
from src.tools.github_tools import get_github_tools
from src.tools.clickup_tools import get_clickup_tools
from src.tools.research_tools import get_research_tools
from src.tools.gcp_tools import get_gcp_tools
from src.tools.firebase_tools import get_firebase_tools
from src.tools.vercel_tools import get_vercel_tools

# DB Setup for points
def init_db():
    conn = sqlite3.connect("points.db")
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS points (id INTEGER PRIMARY KEY, task TEXT, points INTEGER)''')
    conn.commit()
    conn.close()

init_db()

def build_graph():
    """
    Builds the Enterprise Kaizen Framework Graph.
    """
    workflow = StateGraph(AgentState)
    
    # 1. Tools
    all_tools = get_github_tools() + get_clickup_tools() + get_research_tools() + get_gcp_tools() + get_firebase_tools() + get_vercel_tools()
    
    # Common LLM
    llm = ChatGoogleGenerativeAI(model="gemini-2.5-pro")
    llm_with_tools = llm.bind_tools(all_tools)
    
    # --- ROUTER NODE ---
    def get_msg_text(msg) -> str:
        content = msg.content
        if isinstance(content, list):
            return " ".join([str(c.get("text", "")) for c in content if isinstance(c, dict) and "text" in c])
        return str(content)

    def task_router(state: AgentState):
        messages = state.get("messages", [])
        if not messages:
            return {"status": "simple"}
        last_msg = get_msg_text(messages[-1]).lower()
        if "time" in last_msg or "hello" in last_msg or len(last_msg) < 15:
            return {"status": "simple"}
        return {"status": "complex"}
        
    def simple_executor(state: AgentState):
        response = llm.invoke([SystemMessage(content="You are a simple assistant. Answer briefly.")] + state["messages"])
        return {"messages": [response], "points": 1}

    # --- THINKERS LAYER ---
    def lead_thinker(state: AgentState):
        return {"task_description": get_msg_text(state["messages"][-1])}
        
    def pro_researcher(state: AgentState):
        msg = SystemMessage(content="You are the Pro-Researcher. Find edge cases and deep research.")
        res = llm.invoke([msg] + state["messages"])
        return {"research_notes": res.content, "messages": [res]}
        
    def critic_advocate(state: AgentState):
        msg = SystemMessage(content="You are the Devil's Advocate. Criticize the research and find flaws.")
        res = llm.invoke([msg] + state["messages"])
        return {"critic_flaws": res.content, "messages": [res]}
        
    def thinker_docs(state: AgentState):
        msg = SystemMessage(content="You are Documentation Asst. Write the final Thinker Strategy Plan.")
        res = llm.invoke([msg] + state["messages"])
        return {"thinker_plan": res.content, "messages": [res]}

    # --- EXECUTORS LAYER ---
    def lead_executor(state: AgentState):
        msg = SystemMessage(content="You are Lead Executor. Execute the Thinker Plan.")
        res = llm_with_tools.invoke([msg] + state["messages"])
        return {"messages": [res]}
        
    # Tool execution node (built-in)
    executor_action = ToolNode(all_tools)
    
    def microscopic_qa(state: AgentState):
        msg = SystemMessage(content="You are Microscopic QA. Read the execution logs line by line for any damage. DO NOT run tools.")
        res = llm.invoke([msg] + state["messages"])
        return {"microscopic_qa_report": res.content, "messages": [res]}
        
    def execution_docs(state: AgentState):
        msg = SystemMessage(content="You are Execution Docs. Prove the Kaizen effort (what extra things we fixed).")
        res = llm.invoke([msg] + state["messages"])
        return {"kaizen_improvements": res.content, "messages": [res]}

    # --- REVIEW & DB LAYER ---
    def thinker_review(state: AgentState):
        msg = SystemMessage(content="You are Thinker Review. Does the execution meet our standard? Reply ACCEPT or REJECT.")
        res = llm.invoke([msg] + state["messages"])
        status = "approved" if "ACCEPT" in res.content.upper() else "rejected"
        return {"status": status, "messages": [res]}
        
    def c_suite_approval(state: AgentState):
        # This is the Human-in-the-loop node.
        # Graph will pause here. User provides points.
        return state
        
    def db_writer(state: AgentState):
        conn = sqlite3.connect("points.db")
        c = conn.cursor()
        pts = state.get("points", 0)
        c.execute("INSERT INTO points (task, points) VALUES (?, ?)", (state.get("task_description", "Unknown"), pts))
        conn.commit()
        conn.close()
        return state

    # --- ADD NODES ---
    workflow.add_node("task_router", task_router)
    workflow.add_node("simple_executor", simple_executor)
    workflow.add_node("lead_thinker", lead_thinker)
    workflow.add_node("pro_researcher", pro_researcher)
    workflow.add_node("critic_advocate", critic_advocate)
    workflow.add_node("thinker_docs", thinker_docs)
    workflow.add_node("lead_executor", lead_executor)
    workflow.add_node("executor_action", executor_action)
    workflow.add_node("microscopic_qa", microscopic_qa)
    workflow.add_node("execution_docs", execution_docs)
    workflow.add_node("thinker_review", thinker_review)
    workflow.add_node("c_suite_approval", c_suite_approval)
    workflow.add_node("db_writer", db_writer)

    # --- ADD EDGES ---
    workflow.add_edge(START, "task_router")
    
    # Router logic
    def route_task(state: AgentState) -> str:
        return "simple_executor" if state.get("status") == "simple" else "lead_thinker"
    workflow.add_conditional_edges("task_router", route_task, {"simple_executor": "simple_executor", "lead_thinker": "lead_thinker"})
    
    workflow.add_edge("simple_executor", "c_suite_approval")
    
    # Thinker flow
    workflow.add_edge("lead_thinker", "pro_researcher")
    workflow.add_edge("pro_researcher", "critic_advocate")
    workflow.add_edge("critic_advocate", "thinker_docs")
    workflow.add_edge("thinker_docs", "lead_executor")
    
    # Executor flow (Tool loop)
    workflow.add_conditional_edges("lead_executor", tools_condition, {"tools": "executor_action", END: "microscopic_qa"})
    workflow.add_edge("executor_action", "lead_executor")
    
    workflow.add_edge("microscopic_qa", "execution_docs")
    workflow.add_edge("execution_docs", "thinker_review")
    
    # Review routing
    def review_router(state: AgentState) -> str:
        return "c_suite_approval" if state.get("status") == "approved" else "lead_executor"
    workflow.add_conditional_edges("thinker_review", review_router, {"c_suite_approval": "c_suite_approval", "lead_executor": "lead_executor"})
    
    workflow.add_edge("c_suite_approval", "db_writer")
    workflow.add_edge("db_writer", END)
    
    # Interrupt before C-Suite
    return workflow.compile(interrupt_before=["c_suite_approval"])

graph = build_graph()
