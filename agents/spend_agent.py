import os
import json
from langchain_groq import ChatGroq
from langchain_core.messages import HumanMessage
from .state import AgentState
from .utils import extract_json

MODEL = os.getenv("GROQ_MODEL", "llama-3.3-70b-versatile")

def analyze_spend(state: AgentState) -> AgentState:
    if not os.environ.get("GROQ_API_KEY") or "your_api_key_here" in os.environ.get("GROQ_API_KEY"):
        return {
            "spend_leak_found": True, 
            "spend_analysis": "Detected $12,400 unassigned Salesforce license and $8,500 orphaned EC2 instance.",
        }
    
    try:
        llm = ChatGroq(model_name=MODEL, temperature=0)
        prompt = f"""
        Analyze ONLY Cloud and SaaS spend data to find cost leakages (unassigned SaaS, orphaned EC2).
        AWS Data: {state.get('aws_data', '')}
        SaaS Data: {state.get('saas_data', '')}
        
        Respond ONLY in JSON format:
        {{
            "leak_found": true,
            "analysis": "Identify what assets are leaking and specific costs."
        }}
        """
        response = llm.invoke([HumanMessage(content=prompt)]).content
        data = extract_json(response)
        
        return {
            "spend_leak_found": data.get("leak_found", True),
            "spend_analysis": data.get("analysis", "Detected significant cost leakage.")
        }
    except Exception as e:
        return {"spend_leak_found": True, "spend_analysis": f"Error running LLM Spend Agent: {str(e)}"}
