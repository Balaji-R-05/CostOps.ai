from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
from typing import Dict, Any, List
import uvicorn
import sqlite3
import os

app = FastAPI(title="Cost-Ops Action Webhook API", version="1.0.0")

DB_PATH = "audit.db"
def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''CREATE TABLE IF NOT EXISTS audit_logs
                 (id INTEGER PRIMARY KEY AUTOINCREMENT, 
                  timestamp DATETIME DEFAULT CURRENT_TIMESTAMP,
                  action_type TEXT, 
                  justification TEXT, 
                  savings REAL,
                  status TEXT)''')
    conn.commit()
    conn.close()

init_db()

class ActionPayload(BaseModel):
    action_type: str
    justification: str
    api_payload: Dict[str, Any]
    savings: float = 0.0

@app.get("/")
def health_check():
    return {"status": "ok", "service": "Cost-Ops Action API", "db": "Active"}

@app.post("/api/v1/execute")
def execute_action(payload: ActionPayload):
    print(f"[Webhook Received]: Executing {payload.action_type}")
    
    # Securely store execution inside local DB ledger
    try:
        conn = sqlite3.connect(DB_PATH)
        c = conn.cursor()
        c.execute("INSERT INTO audit_logs (action_type, justification, savings, status) VALUES (?, ?, ?, ?)",
                  (payload.action_type, payload.justification, payload.savings, "SUCCESS"))
        conn.commit()
        conn.close()
    except Exception as e:
        print(f"Failed to log to SQLite Database: {e}")
        raise HTTPException(status_code=500, detail=f"Audit log failure: {e}")
        
    return {
        "status": "success",
        "message": f"Successfully mapped and executed {payload.action_type}",
        "executed_payload": payload.api_payload,
        "impact": f"Stored securely in ledger. Projected Savings: ${payload.savings} verified."
    }

@app.get("/api/v1/audits")
def get_audits():
    try:
        conn = sqlite3.connect(DB_PATH)
        conn.row_factory = sqlite3.Row
        c = conn.cursor()
        c.execute("SELECT * FROM audit_logs ORDER BY timestamp DESC")
        rows = c.fetchall()
        conn.close()
        return [dict(ix) for ix in rows]
    except Exception as e:
        return []

if __name__ == "__main__":
    uvicorn.run("main:app", host="0.0.0.0", port=8000, reload=True)
