from datetime import datetime
from typing import Optional, List, Dict, Any
from pydantic import BaseModel, Field, ConfigDict


class AgentExecutionRequest(BaseModel):
    prompt: str = Field(..., min_length=2, json_schema_extra={"example": "Calculate ETA and fuel consumption for Heavy Truck from San Francisco to San Jose."})
    session_id: Optional[str] = Field(default=None, json_schema_extra={"example": "sess-9901"})
    context: Optional[Dict[str, Any]] = Field(default=None, json_schema_extra={"example": {"origin_lat": 37.7749, "origin_lon": -122.4194, "dest_lat": 37.3382, "dest_lon": -121.8863, "vehicle_type": "Heavy Truck"}})


class AgentToolCallLog(BaseModel):
    agent: str
    tool: str
    output: Any


class AgentExecutionResponse(BaseModel):
    run_id: str
    session_id: str
    user_prompt: str
    intent: str
    final_response: str
    tool_calls: List[Dict[str, Any]]
    execution_time_sec: float


class AgentRunHistoryResponse(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: str
    session_id: str
    agent_name: str
    input_text: str
    output_text: str
    tool_calls_json: Optional[Any] = None
    execution_time_sec: Optional[float] = None
    created_at: datetime
