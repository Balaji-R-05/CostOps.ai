from langgraph.graph import StateGraph, END
from .state import AgentState
from .spend_agent import analyze_spend
from .sla_agent import analyze_sla
from .action_orchestrator import draft_playbook

import sys
import os
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))

from data_providers.aws_provider import AWSCostProvider
from data_providers.saas_provider import SaaSProvider
from data_providers.sla_provider import SLAMetricsProvider

def run_ingestion(state: AgentState) -> AgentState:
    aws_data = AWSCostProvider().fetch_data()
    saas_data = SaaSProvider().fetch_data()
    sla_data = SLAMetricsProvider().fetch_data()
    
    return {
        "aws_data": aws_data,
        "saas_data": saas_data,
        "sla_data": sla_data
    }

builder = StateGraph(AgentState)

builder.add_node("ingestion", run_ingestion)
builder.add_node("spend_agent", analyze_spend)
builder.add_node("sla_agent", analyze_sla)
builder.add_node("action_orchestrator", draft_playbook)

# Define Parallel Routing Logic
builder.set_entry_point("ingestion")
builder.add_edge("ingestion", "spend_agent")
builder.add_edge("ingestion", "sla_agent")

builder.add_edge("spend_agent", "action_orchestrator")
builder.add_edge("sla_agent", "action_orchestrator")
builder.add_edge("action_orchestrator", END)

orchestrator_graph = builder.compile()

def run_pipeline() -> dict:
    initial_state = {
        "aws_data": "", "saas_data": "", "sla_data": "", 
        "spend_analysis": "", "spend_leak_found": False,
        "sla_analysis": "", "sla_breach_found": False,
        "combined_analysis": "", "jira_ticket_mock": "", "slack_alert_mock": "",
        "proposed_action": "", "action_payload": None
    }
    return orchestrator_graph.invoke(initial_state)

if __name__ == "__main__":
    from dotenv import load_dotenv
    load_dotenv()
    print("Booting Parallel Architecture:")
    res = run_pipeline()
    print("Graph Executed. Final Analysis payload:\n", res["action_payload"])
