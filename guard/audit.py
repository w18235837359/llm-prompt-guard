from pathlib import Path
import json
from guard.config import LOGS_PATH
from datetime import datetime
class AuditLogger:
    def __init__(self,logs_path:Path|str|None =None):
        self.logs_path =Path(logs_path) if logs_path is not None else Path(LOGS_PATH)
        self.logs_path.parent.mkdir(parents=True,exist_ok=True)
    def log(self,text:str,result:dict) -> dict:
        record ={
            "timestamp":datetime.now().isoformat(timespec="seconds"),
            "text_length":len(text),
            "text_preview":text[:200]
        }
        record.update(result)
        with open(self.logs_path,'a',encoding='utf-8') as f:
            f.write(json.dumps(record,ensure_ascii=False) + "\n")
        return record
    def read_recent(self,limit:int=20) -> list[dict]:
        if not self.logs_path.exists():
            return []
        with open(self.logs_path,'r',encoding='utf-8') as f:
            lines =[line.strip() for line in f if line.strip()]
        records =[json.loads(line) for line in lines[-limit:]]
        return list(reversed(records))

