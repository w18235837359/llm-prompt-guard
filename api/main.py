from pydantic import BaseModel,Field
from contextlib import asynccontextmanager
from typing import Literal
from fastapi import FastAPI,HTTPException,Request,Header,Query
from guard.audit import AuditLogger
from guard.pipeline import GuardPipeline
import os,threading
class GuardRequest(BaseModel):
    text:str =Field(...,min_length=1,max_length=20000,description='待检测文本')
    source_type:Literal["user_input","tool_output","rag_chunk"] ="user_input"
class GuardResponse(BaseModel):
    blocked:bool
    risk_score:float
    hit_layer:str
    latency_ms:float
    reason:str
    source_type:str
    chunks_checked:int
@asynccontextmanager
async def lifespan(app:FastAPI):
    app.state.pipeline =GuardPipeline()
    app.state.audit_logger =AuditLogger()
    app.state.lock =threading.Lock()
    yield
    app.state.pipeline =None
app =FastAPI(title="LLM Prompt Guard API",lifespan=lifespan)

@app.get("/health")
def health():
    return {"status":"ok"}
@app.post("/v1/guard/check",response_model=GuardResponse)
def check_prompt_api(req:GuardRequest,request:Request):
    if not req.text.strip():
        raise HTTPException(status_code=400,detail="输入的文本不能为空")
    with request.app.state.lock:
       result =request.app.state.pipeline.check(req.text, source_type=req.source_type)
       request.app.state.audit_logger.log(req.text, result)
    return result
@app.get("/v1/guard/logs")
def get_audit_logs(request:Request,limit:int =Query(default=20,ge=1,le=200),x_api_key:str|None =Header(default=None)):
    expected_key =os.getenv("AUDIT_API_KEY","").strip()
    if expected_key and x_api_key != expected_key:
        raise HTTPException(status_code=401,detail="Invalid or missing API key")
    return {"logs":request.app.state.audit_logger.read_recent(limit=limit)}
if __name__ == '__main__':
    import uvicorn
    uvicorn.run(app=app)