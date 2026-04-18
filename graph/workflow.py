from datetime import datetime
from typing import TypedDict, Any

from langgraph.graph import StateGraph, END

from agents.memory_agent import MemoryAgent
from agents.task_planner_agent import PlannerAgent
from agents.calendar_agent import CalendarAgent
from agents.email_agent import EmailAgent
from agents.task_manager import TaskManager


# ✅ Initialize agents
memory_agent = MemoryAgent()
planner_agent = PlannerAgent()
calendar_agent = CalendarAgent()
email_agent = EmailAgent()
task_manager = TaskManager()


# 🧠 State
class AgentState(TypedDict, total=False):
    mode: str
    input: str
    context: str
    plan: dict
    result: Any
    source: str
    timestamp: str


# 📥 Step 1: Input (User / Email)
def get_input(state: AgentState) -> AgentState:
    mode = state.get("mode", "user")

    if mode == "email":
        emails = email_agent.fetch_unread_emails()

        if not emails:
            return {
                **state,
                "input": "",
                "mode": "user",  # ✅ RESET
                "result": "No unread emails"
            }

        latest = emails[0]

        combined_text = f"""
Subject: {latest.get('subject', '')}
From: {latest.get('sender', '')}
Message: {latest.get('body', '')}
""".strip()

        return {
            **state,
            "input": combined_text,
            "mode": "user",  # ✅ RESET AFTER USE
        }

    return state
# 🧠 Step 2: Memory Retrieval
def retrieve_memory(state: AgentState) -> AgentState:
    user_input = state.get("input", "")
    context = memory_agent.retrieve(user_input) if user_input else ""

    return {**state, "context": context}


# 🧠 Step 3: Planning (Gemini)
def plan_action(state: AgentState) -> AgentState:
    user_input = state.get("input", "")
    context = state.get("context", "")

    plan = planner_agent.plan(user_input, context)

    return {**state, "plan": plan}


# 🔀 Step 4: Routing
def route_action(state: AgentState) -> str:
    if state.get("result") == "No unread emails":
        return "store"

    plan = state.get("plan", {})
    action = plan.get("action")

    if action == "create_task":
        return "task"

    if action == "schedule_event":
        return "calendar"

    return "store"


# ⚙️ Step 5A: GitHub Task Execution
def execute_task(state: AgentState) -> AgentState:
    plan = state.get("plan", {})

    result = task_manager.execute(
        action=plan.get("action"),
        data=plan.get("data", {})
    )

    return {**state, "result": result}


# 📅 Step 5B: Calendar Execution
def execute_calendar(state: AgentState) -> AgentState:
    plan = state.get("plan", {})
    data = plan.get("data", {})

    try:
        result = calendar_agent.create_event(data)
    except TypeError:
        result = calendar_agent.create_event(
            title=data.get("title", ""),
            description=data.get("description", ""),
            start_time=data.get("start_time", ""),
            end_time=data.get("end_time", "")
        )

    return {**state, "result": result}


# 💾 Step 6: Store Memory
def store_memory(state: AgentState) -> AgentState:
    memory_agent.store(
        user_input=state.get("input", ""),
        response=state.get("result", state.get("plan", {})),
        metadata={
            "source": state.get("source", "user"),
            "context": state.get("context", ""),
            "plan": state.get("plan", {}),
            "timestamp": state.get("timestamp", datetime.utcnow().isoformat())
        }
    )

    return state


# 🧠 Build Graph
def build_graph():
    graph = StateGraph(AgentState)

    graph.add_node("get_input", get_input)
    graph.add_node("retrieve_memory", retrieve_memory)
    graph.add_node("plan_action", plan_action)
    graph.add_node("execute_task", execute_task)
    graph.add_node("execute_calendar", execute_calendar)
    graph.add_node("store_memory", store_memory)

    graph.set_entry_point("get_input")

    graph.add_edge("get_input", "retrieve_memory")
    graph.add_edge("retrieve_memory", "plan_action")

    graph.add_conditional_edges(
        "plan_action",
        route_action,
        {
            "task": "execute_task",
            "calendar": "execute_calendar",
            "store": "store_memory"
        }
    )

    graph.add_edge("execute_task", "store_memory")
    graph.add_edge("execute_calendar", "store_memory")
    graph.add_edge("store_memory", END)

    return graph.compile()