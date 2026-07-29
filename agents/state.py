from typing import TypedDict, List, Dict, Any, Optional


class AgentState(TypedDict):
    """
    Typed State container for LangGraph Multi-Agent Orchestration Workflow.
    """
    session_id: str
    user_prompt: str
    intent: str  # DISPATCH, MAINTENANCE, OPTIMIZATION, FLEET_STATUS, GENERAL_QA
    context: Dict[str, Any]
    tool_calls: List[Dict[str, Any]]
    specialist_output: Dict[str, Any]
    final_response: str
    execution_time_sec: float
