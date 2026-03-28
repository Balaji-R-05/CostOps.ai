from typing import TypedDict, Dict, Any, Optional

class AgentState(TypedDict):
    aws_data: str
    saas_data: str
    sla_data: str
    
    spend_analysis: str
    spend_leak_found: bool
    
    sla_analysis: str
    sla_breach_found: bool

    combined_analysis: str
    jira_ticket_mock: str
    slack_alert_mock: str
    proposed_action: str
    action_payload: Optional[Dict[str, Any]]
