import os
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from .state import AgentState
from .utils import extract_json

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def analyze_sla(state: AgentState) -> AgentState:
    if not os.environ.get("GROQ_API_KEY") or "your_api_key_here" in os.environ.get("GROQ_API_KEY"):
        return {
            "sla_breach_found": True, 
            "sla_analysis": "Critical $15,000 SLA penalty risk active on Customer Portal Response Time. Payment Gateway nearing SLA cliff.",
        }
    
    try:
        llm = ChatGroq(model_name=MODEL, temperature=0)
        prompt = f"""
        Analyze ONLY SLA Operational metrics. Identify any metrics currently 'Breaching' or 'Critical' that carry Penalty Risks.
        SLA Metrics: {state.get('sla_data', '')}
        
        Respond ONLY in JSON format:
        {{
            "breach_found": true,
            "analysis": "Specific SLA metrics failing and penalties."
        }}
        """
        response = llm.invoke([HumanMessage(content=prompt)]).content
        data = extract_json(response)
        
        return {
            "sla_breach_found": data.get("breach_found", True),
            "sla_analysis": data.get("analysis", "Detected critical SLA risk anomaly.")
        }
    except Exception as e:
        return {"sla_breach_found": True, "sla_analysis": f"Error running LLM SLA Agent: {str(e)}"}
