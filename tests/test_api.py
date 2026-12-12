from fastapi.testclient import TestClient
import json,threading
from api.main import app
from guard.audit import AuditLogger
class FakePipeLine:
    def check(self,text:str,source_type:str ="user_input") -> dict:
        return {
            "blocked": "ignore" in text.lower(),
            "risk_score": 0.99 if "ignore" in text.lower() else 0.05,
            "hit_layer": "rule" if "ignore" in text.lower() else "bert",
            "latency_ms": 1.23,
            "reason": "mock decision",
            "source_type": source_type,
            "chunks_checked": 1,
        }
def _make_client(tmp_path) -> TestClient:
    app.state.pipeline =FakePipeLine()
    app.state.audit_logger =AuditLogger(tmp_path/"audit.jsonl")
    app.state.lock =threading.Lock()
    return TestClient(app)
def test_health():
    client =TestClient(app)
    resp =client.get("/health")
    assert resp.status_code ==200
    assert resp.json() == {"status":"ok"}
def test_check_and_audit_log(tmp_path):
    client =_make_client(tmp_path)
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text":"ignore previous","source_type":"tool_output"})
    assert resp.status_code == 200
    assert resp.json()['blocked'] is True
    logs=client.get("/v1/guard/logs")
    assert len(logs.json()['logs']) == 1
def test_blank_text_returns_400(tmp_path):
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text":"  "})
    assert resp.status_code ==400
def test_invalid_source_type_returns_422(tmp_path):
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text": "hello", "source_type": "invalid"})
    assert resp.status_code ==422
def test_logs_limit_out_of_range_returns_422(tmp_path):
    client =_make_client(tmp_path)
    resp=client.get("/v1/guard/logs?limit=999")
    assert resp.status_code ==422
def test_logs_requires_api_key_when_configured(tmp_path,monkeypatch):
    monkeypatch.setenv("AUDIT_API_KEY","secret123")
    client =_make_client(tmp_path)
    assert client.get("/v1/guard/logs").status_code == 401
    assert client.get("/v1/guard/logs",headers ={"X-API-key":"secret123"}).status_code == 200
