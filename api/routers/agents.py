from typing import List, Optional
from fastapi import APIRouter, Depends, HTTPException, Query, status
from sqlalchemy.ext.asyncio import AsyncSession

from api.deps import get_db, get_current_user, require_roles
from db.models.user import User, UserRole
from db.models.agent_run import AgentRun
from agents.service import agent_service
from api.schemas.agent import (
    AgentExecutionRequest,
    AgentExecutionResponse,
    AgentRunHistoryResponse,
)

router = APIRouter(prefix="/agents", tags=["AI Agents & Orchestration"])


@router.post("/execute", response_model=AgentExecutionResponse, summary="Execute Multi-Agent Orchestrator workflow")
async def execute_agent_workflow(
    req: AgentExecutionRequest,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await agent_service.execute_agent(
        prompt=req.prompt,
        session_id=req.session_id,
        context=req.context,
        db=db,
    )


@router.get("/runs", response_model=List[AgentRunHistoryResponse], summary="List stored multi-agent execution run logs")
async def list_agent_runs(
    session_id: Optional[str] = Query(None, description="Filter by session ID"),
    skip: int = Query(0, ge=0),
    limit: int = Query(100, ge=1, le=500),
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    return await agent_service.get_runs(
        session_id=session_id,
        skip=skip,
        limit=limit,
        db=db,
    )


@router.get("/runs/{run_id}", response_model=AgentRunHistoryResponse, summary="Fetch agent execution run details by ID")
async def get_agent_run(
    run_id: str,
    db: AsyncSession = Depends(get_db),
    current_user: User = Depends(get_current_user),
):
    record = await db.get(AgentRun, run_id)
    if not record:
        raise HTTPException(
            status_code=status.HTTP_404_NOT_FOUND,
            detail=f"Agent run log with ID '{run_id}' not found."
        )
    return record
