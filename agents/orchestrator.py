import time
import uuid
from typing import Dict, Any, List, Optional
from agents.state import AgentState
from agents.tools import (
    get_fleet_status_tool,
    predict_eta_tool,
    predict_fuel_tool,
    predict_maintenance_risk_tool,
    solve_vrptw_routes_tool,
)


class MultiAgentOrchestrator:
    """
    LangGraph Multi-Agent Orchestration Graph Coordinator.
    Routes user prompt to Specialist Agents (Dispatch, Maintenance, Optimizer) and synthesizes insights.
    """

    def router_node(self, state: AgentState) -> AgentState:
        """
        Classifies user prompt intent.
        """
        prompt_lower = state["user_prompt"].lower()

        if any(kw in prompt_lower for kw in ["eta", "duration", "dispatch", "travel time", "arr", "speed"]):
            state["intent"] = "DISPATCH"
        elif any(kw in prompt_lower for kw in ["maint", "breakdown", "engine", "temp", "health", "risk", "odometer", "repair"]):
            state["intent"] = "MAINTENANCE"
        elif any(kw in prompt_lower for kw in ["optimize", "vrp", "routing", "route", "saving", "waypoint"]):
            state["intent"] = "OPTIMIZATION"
        elif any(kw in prompt_lower for kw in ["fleet", "status", "active", "utilization", "how many"]):
            state["intent"] = "FLEET_STATUS"
        else:
            state["intent"] = "GENERAL_QA"

        return state

    def dispatch_specialist_node(self, state: AgentState) -> AgentState:
        """
        Dispatch Specialist Agent: Handles ETA and fuel consumption queries.
        """
        ctx = state.get("context", {})
        origin_lat = ctx.get("origin_lat", 37.7749)
        origin_lon = ctx.get("origin_lon", -122.4194)
        dest_lat = ctx.get("dest_lat", 37.3382)
        dest_lon = ctx.get("dest_lon", -121.8863)
        v_type = ctx.get("vehicle_type", "Heavy Truck")

        eta_res = predict_eta_tool(origin_lat, origin_lon, dest_lat, dest_lon, v_type)
        fuel_res = predict_fuel_tool(eta_res["distance_km"], ctx.get("load_weight_kg", 10000.0), v_type)

        state["tool_calls"].append({
            "agent": "DispatchSpecialist",
            "tool": "predict_eta_tool",
            "output": eta_res,
        })
        state["tool_calls"].append({
            "agent": "DispatchSpecialist",
            "tool": "predict_fuel_tool",
            "output": fuel_res,
        })

        state["specialist_output"] = {
            "eta": eta_res,
            "fuel": fuel_res,
        }
        return state

    def maintenance_specialist_node(self, state: AgentState) -> AgentState:
        """
        Maintenance Specialist Agent: Evaluates vehicle health and breakdown risks.
        """
        ctx = state.get("context", {})
        odo = ctx.get("odometer_km", 185000.0)
        days = ctx.get("days_since_maintenance", 145.0)
        temp = ctx.get("avg_engine_temp", 98.5)

        maint_res = predict_maintenance_risk_tool(odo, days, temp)

        state["tool_calls"].append({
            "agent": "MaintenanceSpecialist",
            "tool": "predict_maintenance_risk_tool",
            "output": maint_res,
        })

        state["specialist_output"] = {
            "maintenance": maint_res,
        }
        return state

    def optimizer_specialist_node(self, state: AgentState) -> AgentState:
        """
        Optimizer Specialist Agent: Executes OR-Tools VRPTW route optimization.
        """
        ctx = state.get("context", {})
        depot_lat = ctx.get("depot_lat", 37.7749)
        depot_lon = ctx.get("depot_lon", -122.4194)

        vehicles = ctx.get("vehicles", [
            {"vehicle_id": "v1", "plate_no": "TRK-101", "type": "Heavy Truck", "capacity_kg": 20000.0}
        ])
        orders = ctx.get("orders", [
            {"order_id": "o1", "lat": 37.7833, "lon": -122.4167, "weight_kg": 3500.0},
            {"order_id": "o2", "lat": 37.7650, "lon": -122.4000, "weight_kg": 4200.0},
        ])

        opt_res = solve_vrptw_routes_tool(depot_lat, depot_lon, vehicles, orders)

        state["tool_calls"].append({
            "agent": "OptimizerSpecialist",
            "tool": "solve_vrptw_routes_tool",
            "output": opt_res,
        })

        state["specialist_output"] = {
            "optimization": opt_res,
        }
        return state

    def synthesizer_node(self, state: AgentState) -> AgentState:
        """
        Synthesizer Agent: Aggregates tool call logs and specialist outputs into final response.
        """
        intent = state["intent"]
        prompt = state["user_prompt"]
        spec_out = state["specialist_output"]

        if intent == "DISPATCH":
            eta = spec_out.get("eta", {})
            fuel = spec_out.get("fuel", {})
            resp = (
                f"🚚 **Dispatch Recommendation & ETA Analysis:**\n"
                f"- **Predicted Duration:** {eta.get('predicted_duration_minutes', 0)} mins ({eta.get('predicted_duration_hours', 0)} hrs)\n"
                f"- **Distance:** {eta.get('distance_km', 0)} km\n"
                f"- **Estimated Fuel Consumption:** {fuel.get('predicted_fuel_liters', 0)} L (${fuel.get('estimated_cost_usd', 0)})\n"
                f"- **Confidence:** {eta.get('confidence', 0.95) * 100:.0f}%"
            )

        elif intent == "MAINTENANCE":
            maint = spec_out.get("maintenance", {})
            resp = (
                f"🛠️ **Predictive Maintenance Health Report:**\n"
                f"- **Failure Risk Score:** {maint.get('risk_score', 0)}\n"
                f"- **Urgency Level:** **{maint.get('urgency_level', 'LOW')}**\n"
                f"- **Action Plan:** {maint.get('recommended_action', 'None')}"
            )

        elif intent == "OPTIMIZATION":
            opt = spec_out.get("optimization", {})
            metrics = opt.get("metrics", {})
            resp = (
                f"🎯 **VRPTW Route Optimization Solution:**\n"
                f"- **Status:** {opt.get('status', 'FEASIBLE')}\n"
                f"- **Total Distance:** {metrics.get('total_distance_km', 0)} km\n"
                f"- **Distance Saved:** {metrics.get('distance_saved_km', 0)} km ({metrics.get('distance_saved_pct', 0)}%)\n"
                f"- **Fuel Saved:** {metrics.get('fuel_saved_liters', 0)} L (${metrics.get('cost_saved_usd', 0)})\n"
                f"- **CO₂ Emissions Reduced:** {metrics.get('co2_reduction_kg', 0)} kg"
            )

        elif intent == "FLEET_STATUS":
            fleet = get_fleet_status_tool()
            state["tool_calls"].append({
                "agent": "SynthesizerAgent",
                "tool": "get_fleet_status_tool",
                "output": fleet,
            })
            resp = (
                f"📊 **Live Fleet Operations Status:**\n"
                f"- **Active Vehicles:** {fleet['active_vehicles']} / {fleet['total_vehicles']} ({fleet['utilization_rate']} Utilization)\n"
                f"- **Deliveries Today:** {fleet['deliveries_today']} ({fleet['on_time_rate']} On-Time Rate)\n"
                f"- **Maintenance Alerts:** {fleet['maintenance_alerts_count']} Pending\n"
                f"- **ETA Model R² Accuracy:** {fleet['eta_model_accuracy_r2'] * 100:.1f}%"
            )

        else: # GENERAL_QA
            resp = (
                f"🤖 **Fleet AI Assistant:**\n"
                f"Received request: *'{prompt}'*.\n"
                f"I am ready to assist with Dispatch ETA, Predictive Maintenance, VRPTW Route Optimization, or Fleet Status queries."
            )

        state["final_response"] = resp
        return state

    def run(self, user_prompt: str, session_id: Optional[str] = None, context: Optional[Dict[str, Any]] = None) -> AgentState:
        """
        Executes full multi-agent orchestration pipeline.
        """
        start_time = time.perf_counter()

        initial_state: AgentState = {
            "session_id": session_id or f"session-{uuid.uuid4().hex[:8]}",
            "user_prompt": user_prompt,
            "intent": "UNKNOWN",
            "context": context or {},
            "tool_calls": [],
            "specialist_output": {},
            "final_response": "",
            "execution_time_sec": 0.0,
        }

        # 1. Router Node
        state = self.router_node(initial_state)

        # 2. Specialist Node Routing
        intent = state["intent"]
        if intent == "DISPATCH":
            state = self.dispatch_specialist_node(state)
        elif intent == "MAINTENANCE":
            state = self.maintenance_specialist_node(state)
        elif intent == "OPTIMIZATION":
            state = self.optimizer_specialist_node(state)

        # 3. Synthesizer Node
        state = self.synthesizer_node(state)

        state["execution_time_sec"] = round(time.perf_counter() - start_time, 4)
        return state


# Global Singleton Orchestrator Instance
multi_agent_orchestrator = MultiAgentOrchestrator()
