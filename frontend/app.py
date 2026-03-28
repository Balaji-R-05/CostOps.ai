import streamlit as st
import json
import time
import requests
import sys
import os
import pandas as pd
import plotly.express as px

# Import Modular Graph Agent
sys.path.append(os.path.abspath(os.path.join(os.path.dirname(__file__), '..')))
from agents.graph import run_pipeline
from dotenv import load_dotenv

load_dotenv(override=True)

st.set_page_config(page_title="Cost-Ops Crew", page_icon="📈", layout="wide")
st.title("📈 Enterprise Cost Intelligence & Action Ecosystem")

st.sidebar.markdown("### Mounted Provider Plugins")
st.sidebar.success("✅ `AWSCostProvider` (Cloud)")
st.sidebar.success("✅ `SaaSProvider` (Licenses)")
st.sidebar.success("✅ `SLAMetricsProvider` (Datadog)")

if "agent_result" not in st.session_state:
    st.session_state.agent_result = None
if "action_taken" not in st.session_state:
    st.session_state.action_taken = False

tab1, tab2, tab3 = st.tabs(["🚀 Live AI Orchestrator", "📊 Historical Savings Ledger", "🛡️ SLA Penalty Metrics"])

with tab1:
    st.markdown("### Distributed Intelligence Engine")
    st.markdown("Initiate a multi-agent parallel sweep of enterprise systems. The *Cloud Spend AI* and *SLA Uptime AI* will route concurrently and map variables cleanly.")
    
    colA, colB = st.columns([1, 4])
    with colA:
        if st.button("🚨 Sweep Infrastructure", type="primary", use_container_width=True):
            with st.spinner("Ingestion Node Loading Plugins..."):
                time.sleep(1)
            with st.spinner("Parallel Multi-Agents resolving..."):
                try:
                    result = run_pipeline()
                    st.session_state.agent_result = result
                    st.session_state.action_taken = False
                except Exception as e:
                    st.error(f"Pipeline error: {e}")

    if st.session_state.agent_result:
        res = st.session_state.agent_result
        st.markdown("---")
        st.subheader("🔍 Aggregated Playbook Intelligence")
        
        c_slack, c_jira = st.columns(2)
        with c_slack:
            st.info(res.get("slack_alert_mock", "No Slack mock string fetched."))
        with c_jira:
            st.warning(res.get("jira_ticket_mock", "No Jira mock string fetched."))
            
        if res.get("spend_leak_found") or res.get("sla_breach_found"):
            st.markdown("### 📝 Remediation JSON Execution")
            c1, c2 = st.columns(2)
            with c1:
                action_str = res.get("proposed_action", "{}")
                payload_dict = {}
                try:
                    payload_dict = json.loads(action_str) if isinstance(action_str, str) else action_str
                    st.json(payload_dict)
                except:
                    st.write(action_str)
            
            with c2:
                potential_savings = float(payload_dict.get("savings", 0.0)) if isinstance(payload_dict, dict) else 0.0
                st.metric(label="Projected Execution Impact", value=f"${potential_savings:,.2f}", delta="Savings/Penalty Averted")
                
                st.error("⚠️ **Compliance Gateway Hold**\n\nThe AI system requires a human signing key to execute the remediation.")
                
                if not st.session_state.action_taken:
                    if st.button("✅ Approve Incident Resolution Playbook"):
                        with st.spinner("Resolving via Webhook..."):
                            try:
                                resp = requests.post("http://localhost:8000/api/v1/execute", json={
                                    "action_type": payload_dict.get("action_type", "TERMINATE") if isinstance(payload_dict, dict) else "UNKNOWN",
                                    "justification": payload_dict.get("justification", "Cost AI Automation") if isinstance(payload_dict, dict) else "",
                                    "api_payload": payload_dict.get("api_payload", {"target": "mocked"}) if isinstance(payload_dict, dict) else {},
                                    "savings": potential_savings
                                })
                                
                                if resp.status_code == 200:
                                    st.success(f"Successfully bridged. Backend Response: {resp.json().get('impact')}")
                                    st.session_state.action_taken = True
                                    time.sleep(1)
                                else:
                                    st.error(f"Failed to execute. Status {resp.status_code}: {resp.text}")
                            except Exception as e:
                                st.error(f"Backend Webhook Failed. Ensure FastAPI is running on Port 8000. Error: {e}")
                    
                    if st.button("❌ Reject Action"):
                        st.toast("Playbook declined by Operator.")
                        st.session_state.agent_result = None
                else:
                    st.success("✅ Remediation Executed. Refer to the Historical Ledger.")

with tab2:
    st.markdown("### Enterprise Capital Recovered (SQLite Ledger)")
    try:
        req = requests.get("http://localhost:8000/api/v1/audits")
        if req.status_code == 200:
            audits = req.json()
            if len(audits) > 0:
                df = pd.DataFrame(audits)
                total_savings = df["savings"].sum()
                st.metric(label="Total Ecosystem Savings (All Time)", value=f"${total_savings:,.2f}")
                df['timestamp'] = pd.to_datetime(df['timestamp'])
                fig = px.bar(df, x="timestamp", y="savings", color="action_type", title="Cost Recovery over Time")
                st.plotly_chart(fig, use_container_width=True)
                st.dataframe(df.style.format({'savings': '${:,.2f}'}), use_container_width=True)
            else:
                st.info("The automated ledger is completely clean. No actions executed yet.")
    except Exception as e:
         st.warning("Ensure the backend API is booted to access the Historical DB: uvicorn backend.main:app --port 8000")

with tab3:
    st.markdown("### Core SLA Health Metrics")
    try:
        base_dir = os.path.dirname(os.path.dirname(__file__))
        sla_df = pd.read_csv(os.path.join(base_dir, "data", "sla_metrics.csv"))
        sla_df['PenaltyRisk_Float'] = sla_df['PenaltyRisk'].replace('[\$,]', '', regex=True).astype(float)
        c1, c2 = st.columns(2)
        with c1:
            st.dataframe(sla_df.drop(columns=['PenaltyRisk_Float']))
        with c2:
            fig2 = px.pie(sla_df, values='PenaltyRisk_Float', names='Service', title="SLA Capital Risk by Microservice", hole=0.3)
            st.plotly_chart(fig2, use_container_width=True)
    except Exception as e:
        st.error(f"Failed mounting SLAs: {e}")
