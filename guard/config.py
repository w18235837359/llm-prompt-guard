import os
from pathlib import Path
from dotenv import load_dotenv

PROJECT_ROOT = Path(__file__).resolve().parent.parent
load_dotenv(PROJECT_ROOT / ".env", override=False)


def resolve_path(env_key: str, default_rel: str) -> Path:
    raw = os.getenv(env_key, "").strip()
    p = Path(raw) if raw else Path(default_rel)
    return p.resolve() if p.is_absolute() else (PROJECT_ROOT / p).resolve()


# 数据路径
PROCESSED_DATA_DIR = resolve_path("PROCESSED_DATA_DIR", "data/processed")
TRAIN_FILE = PROCESSED_DATA_DIR / "train.jsonl"
VAL_FILE = PROCESSED_DATA_DIR / "val.jsonl"
TEST_FILE = PROCESSED_DATA_DIR / 'test.jsonl'
LOGS_PATH ="logs/audit/jsonl"

# 模型与输出目录
BASE_MODEL = os.getenv("CLASSIFIER_BASE_MODEL", "").strip() or "bert-base-uncased"
MODEL_DIR = resolve_path("CLASSIFIER_MODEL_DIR", "models/bert_prompt_guard")
OUTPUT_DIR = resolve_path("TRAIN_OUTPUT_DIR", "output")
_local_qwen = resolve_path("QWEN_BASE_MODEL", "models/Qwen2.5-1.5B-Instruct")
QWEN_MODEL = _local_qwen if _local_qwen.exists() else (os.getenv("QWEN_BASE_MODEL", "").strip() or "Qwen/Qwen2.5-1.5B-Instruct")
QWEN_LORA_R8_DIR = resolve_path("QWEN_LORA_R8_DIR", "models/qwen_qlora_r8")
QWEN_LORA_R16_DIR = resolve_path("QWEN_LORA_R16_DIR", "models/qwen_qlora_r16")
