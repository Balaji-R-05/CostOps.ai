import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from .state import AgentState
from .utils import extract_json

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def draft_playbook(state: AgentState) -> AgentState:
    combined = f"""
    [FINANCIAL RISK ANALYSIS]
    {state.get('spend_analysis', 'None')}
    
    [SLA RISK ANALYSIS]
    {state.get('sla_analysis', 'None')}
    """
    
    if not os.environ.get("GROQ_API_KEY") or "your_api_key_here" in os.environ.get("GROQ_API_KEY"):
        mock_payload = {
            "action_type": "MULTI_RESOURCE_OPTIMIZATION",
            "justification": "Mitigating combined financial leaks and escalating SLA penalty risks.",
            "api_payload": {"target_id": "customer-portal-and-billing", "command": "scale_and_revoke"},
            "savings": 35900.00
        }
        mock_jira = "### JIRA: [COST-OP-001] Immediate Production Override\n**Priority:** P1 Critical\n\nCombined automation playbook drafted to prevent massive SLA fines and plug capital leaks."
        mock_slack = "🚨 **AI OPERATIONS ALERT** 🚨\nOrchestrator identified $35,900 in cumulative leakages and impending downtime. Remediation playbook drafted awaiting approval."
        
        return {
            "combined_analysis": combined,
            "proposed_action": json.dumps(mock_payload, indent=2), 
            "action_payload": mock_payload,
            "jira_ticket_mock": mock_jira,
            "slack_alert_mock": mock_slack
        }
        
    try:
        llm = ChatGroq(model_name=MODEL, temperature=0)
        prompt = f"""
        Based on this aggregated intelligence report from two parallel AI agents: 
        {combined}
        
        Draft an action payload to resolve these issues. You MUST generate a mock JIRA Ticket description and a Slack alert notification based on the data.
        Respond ONLY in valid JSON format matching this schema closely:
        {{
            "webhook": {{
                "action_type": "RESOLUTION_LOGIC",
                "justification": "Why this action is taken",
                "api_payload": {{"target": "item_id", "command": "mitigate"}},
                "savings": 35900.00
            }},
            "jira": "markdown formatted jira ticket text",
            "slack": "markdown formatted slack alert"
        }}
        """
        response = llm.invoke([HumanMessage(content=prompt)]).content
        data = extract_json(response)
        
        webhook_data = data.get("webhook", {})
        
        return {
            "combined_analysis": combined,
            "proposed_action": json.dumps(webhook_data, indent=2), 
            "action_payload": webhook_data,
            "jira_ticket_mock": data.get("jira", "Failed to generate JIRA formatting"),
            "slack_alert_mock": data.get("slack", "Failed to generate Slack formatting")
        }
        
    except Exception as e:
        err_data = {"error": str(e), "savings": 0.0}
        return {
            "combined_analysis": combined,
            "proposed_action": json.dumps(err_data), 
            "action_payload": err_data,
            "jira_ticket_mock": "Error formatting tickets.",
            "slack_alert_mock": "Error formatting slack."
        }
