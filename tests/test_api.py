from fastapi.testclient import TestClient
import json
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
    return TestClient(app)
def test_herlth():
    client =TestClient(app)
    resp =client.get("/health")
    assert resp.status_code ==200
    assert resp.json() == {"status":"ok"}
def test_check_and_audit_log(tmp_path):
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text":"ignore previous","source_type":"tool_output"})
    assert resp.status_code == 200
    assert resp.json()['blocked'] is True
    logs=_make_client(tmp_path).get("/v1/guard/logs")
    assert len(logs.json()['logs']) == 1
def test_blank_text_returns_400(tmp_path):
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text":"  "})
    assert resp.status_code ==400
def test_invalid_source_type_returns_422(tmp_path):
    resp =_make_client(tmp_path).post("/v1/guard/check",json={"text": "hello", "source_type": "invalid"})
    assert resp.status_code ==422
