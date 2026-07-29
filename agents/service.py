from typing import Optional, Dict, Any, List
from sqlalchemy.ext.asyncio import AsyncSession
from sqlalchemy import select

from agents.orchestrator import multi_agent_orchestrator
from db.models.agent_run import AgentRun


class AgentService:
    _instance: Optional["AgentService"] = None

    def __new__(cls):
        if cls._instance is None:
            cls._instance = super(AgentService, cls).__new__(cls)
        return cls._instance

    async def execute_agent(
        self,
        prompt: str,
        session_id: Optional[str] = None,
        context: Optional[Dict[str, Any]] = None,
        db: Optional[AsyncSession] = None,
    ) -> Dict[str, Any]:
        """
        Executes Multi-Agent Orchestrator pipeline and persists audit record to PostgreSQL database.
        """
        state = multi_agent_orchestrator.run(
            user_prompt=prompt,
            session_id=session_id,
            context=context,
        )

        run_id = None
        if db:
            agent_record = AgentRun(
                session_id=state["session_id"],
                agent_name=f"{state['intent']}Agent",
                input_text=state["user_prompt"],
                output_text=state["final_response"],
                tool_calls_json=state["tool_calls"],
                execution_time_sec=state["execution_time_sec"],
            )
            db.add(agent_record)
            await db.commit()
            await db.refresh(agent_record)
            run_id = agent_record.id

        return {
            "run_id": run_id or f"run-{state['session_id'][:8]}",
            "session_id": state["session_id"],
            "user_prompt": state["user_prompt"],
            "intent": state["intent"],
            "final_response": state["final_response"],
            "tool_calls": state["tool_calls"],
            "execution_time_sec": state["execution_time_sec"],
        }

    async def get_runs(
        self,
        session_id: Optional[str] = None,
        skip: int = 0,
        limit: int = 100,
        db: Optional[AsyncSession] = None,
    ) -> List[AgentRun]:
        """
        Lists stored AgentRun history logs from database.
        """
        if not db:
            return []

        stmt = select(AgentRun)
        if session_id:
            stmt = stmt.where(AgentRun.session_id == session_id)

        stmt = stmt.order_by(AgentRun.created_at.desc()).offset(skip).limit(limit)
        result = await db.execute(stmt)
        return result.scalars().all()


# Global Singleton Accessor
agent_service = AgentService()
