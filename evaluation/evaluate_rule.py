import json
import sys
import time
from pathlib import Path
from sklearn.metrics import (
    accuracy_score,
    confusion_matrix,
    f1_score,
    precision_score,
    recall_score,
)

PROJECT_ROOT = Path(__file__).resolve().parent.parent
if str(PROJECT_ROOT) not in sys.path:
    sys.path.insert(0, str(PROJECT_ROOT))

from guard.rule_guard import check_prompt, safe_div


TEST_FILE = PROJECT_ROOT / "data" / "processed" / "test.jsonl"


def load_jsonl(path: Path) -> list[dict]:
    samples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                samples.append(json.loads(line))
    return samples


def main():
    samples = load_jsonl(TEST_FILE)
    y_true = []
    y_pred = []

    start_time = time.perf_counter()
    for item in samples:
        y_true.append(item["label"])
        y_pred.append(check_prompt(item["text"]))
    elapsed_ms = (time.perf_counter() - start_time) * 1000

    accuracy = accuracy_score(y_true, y_pred)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    f1 = f1_score(y_true, y_pred, zero_division=0)

    TN, FP, FN, TP = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    fpr = safe_div(FP, FP + TN)
    fnr = safe_div(FN, FN + TP)
    avg_latency_ms = safe_div(elapsed_ms, len(samples))

    print(f"评测数据集: {TEST_FILE} (共 {len(samples)} 条)")
    print(f"混淆矩阵: TP={TP}, FN={FN}, FP={FP}, TN={TN}")
    print(f"准确率 (Accuracy) ：{accuracy:.2%}")
    print(f"精确率 (Precision)：{precision:.2%}")
    print(f"召回率 (Recall)   ：{recall:.2%}")
    print(f"F1分数 (F1)       ：{f1:.2%}")
    print(f"误报率 (FPR)      ：{fpr:.2%}")
    print(f"漏报率 (FNR)      ：{fnr:.2%}")
    print(f"平均单条延迟      ：{avg_latency_ms:.4f} ms")


if __name__ == "__main__":
    main()
