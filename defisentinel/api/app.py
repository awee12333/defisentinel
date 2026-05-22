from fastapi import FastAPI, WebSocket, WebSocketDisconnect
from fastapi.middleware.cors import CORSMiddleware
import json
from ..db import get_db
from ..agents.data_collector import DataCollectorAgent

app = FastAPI(title="DeFiSentinel API", version="0.1.0")

app.add_middleware(CORSMiddleware, allow_origins=["*"], allow_methods=["*"], allow_headers=["*"])

@app.get("/api/status")
def get_status():
    conn = get_db()
    scans = conn.execute("SELECT COUNT(*) as c FROM risk_assessments").fetchone()
    tokens = conn.execute("SELECT COALESCE(SUM(total_tokens),0) as t FROM token_usage").fetchone()
    return {"status": "healthy", "total_scans": scans["c"], "total_tokens": tokens["t"]}

@app.get("/api/protocols")
def get_protocols():
    collector = DataCollectorAgent()
    return {"protocols": [p.model_dump() for p in collector.get_all_protocols()]}

@app.get("/api/assessments")
def get_assessments():
    conn = get_db()
    rows = conn.execute("SELECT * FROM risk_assessments ORDER BY timestamp DESC LIMIT 20").fetchall()
    return {"assessments": [dict(r) for r in rows]}

@app.get("/api/assessments/{protocol}")
def get_assessment(protocol: str):
    conn = get_db()
    row = conn.execute("SELECT * FROM risk_assessments WHERE protocol=? ORDER BY timestamp DESC LIMIT 1", (protocol,)).fetchone()
    if not row:
        return {"error": "not found"}
    result = dict(row)
    result["factors"] = json.loads(result.get("factors_json", "[]"))
    return result

@app.get("/api/alerts")
def get_alerts():
    conn = get_db()
    rows = conn.execute("SELECT * FROM alerts ORDER BY timestamp DESC LIMIT 50").fetchall()
    return {"alerts": [dict(r) for r in rows]}

@app.get("/api/tokens")
def get_tokens():
    conn = get_db()
    rows = conn.execute("SELECT agent_name, SUM(total_tokens) as total, COUNT(*) as calls FROM token_usage GROUP BY agent_name").fetchall()
    return {"agents": [{"name": r["agent_name"], "total_tokens": r["total"], "calls": r["calls"]} for r in rows]}

# WebSocket for real-time alerts
connected_clients: list[WebSocket] = []

@app.websocket("/ws/alerts")
async def websocket_alerts(websocket: WebSocket):
    await websocket.accept()
    connected_clients.append(websocket)
    try:
        while True:
            await websocket.receive_text()
    except WebSocketDisconnect:
        connected_clients.remove(websocket)
