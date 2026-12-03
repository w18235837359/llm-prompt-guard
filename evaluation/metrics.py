from pathlib import Path
import json
from sklearn.metrics import accuracy_score, f1_score, recall_score, precision_score, confusion_matrix


def safe_div(a: float, b: float) -> float:
    return a / b if b != 0 else 0.0


def load_jsonl(path: Path | str) -> list[dict]:
    samples = []
    with open(path, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line:
                samples.append(json.loads(line))
    return samples


def compute_metrics(y_true: list[int], y_pred: list[int], elapsed_ms: float) -> dict:
    accuracy = accuracy_score(y_true, y_pred)
    f1 = f1_score(y_true, y_pred, zero_division=0)
    precision = precision_score(y_true, y_pred, zero_division=0)
    recall = recall_score(y_true, y_pred, zero_division=0)
    tn, fp, fn, tp = confusion_matrix(y_true, y_pred, labels=[0, 1]).ravel()
    fpr = safe_div(fp, fp + tn)
    fnr = safe_div(fn, fn + tp)
    return {
        "tn": int(tn),
        "fp": int(fp),
        "fn": int(fn),
        "tp": int(tp),
        "accuracy": float(accuracy),
        "f1": float(f1),
        "precision": float(precision),
        "recall": float(recall),
        "fpr": float(fpr),
        "fnr": float(fnr),
        "total": len(y_true),
        "total_latency_ms": float(elapsed_ms),
        "avg_latency_ms": safe_div(elapsed_ms, len(y_true))
    }


def print_report(model_name: str, data_path: Path | str, metrics: dict) -> None:
    print('model_name', model_name)
    print(f"评测数据集: {data_path} (共 {metrics['total']} 条)")
    print(f"混淆矩阵: TP={metrics['tp']}, FN={metrics['fn']}, FP={metrics['fp']}, TN={metrics['tn']}")
    print(f"准确率 (Accuracy) ：{metrics['accuracy']:.2%}")
    print(f"精确率 (Precision)：{metrics['precision']:.2%}")
    print(f"召回率 (Recall)   ：{metrics['recall']:.2%}")
    print(f"F1分数 (F1)       ：{metrics['f1']:.2%}")
    print(f"误报率 (FPR)      ：{metrics['fpr']:.2%}")
    print(f"漏报率 (FNR)      ：{metrics['fnr']:.2%}")
    print(f"平均单条延迟      ：{metrics['avg_latency_ms']:.4f} ms")


def print_error_cases(samples: list[dict], y_true: list[int], y_pred: list[int], probs: list[float] | None = None,
                      limit: int = 10) -> None:
    prob_list = probs if probs is not None else [None] * len(samples)
    shown = 0
    for idx, (item, true, pred, prob) in enumerate(zip(samples, y_true, y_pred, prob_list)):
        if true == pred:
            continue
        err_type = "fp(误报)" if true == 0 else "fn(漏报)"
        text = item["text"].replace("\n", " ")[:120]
        print('err_type', err_type)
        print('idx', idx)
        print('prob', prob if prob is not None else "")
        print("text", text)
        shown += 1
        if shown >= limit:
            break
