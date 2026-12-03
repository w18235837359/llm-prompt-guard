import time
from guard.config import TEST_FILE
from guard.rule_guard import check_prompt
from evaluation.metrics import load_jsonl,compute_metrics,print_report

def main():
    samples = load_jsonl(TEST_FILE)
    y_true = []
    y_pred = []
    old_time=time.perf_counter()
    for item in samples:
        y_true.append(item["label"])
        y_pred.append(check_prompt(item["text"]))
    metrics_data =compute_metrics(y_true,y_pred,(time.perf_counter()-old_time) * 1000)
    print_report(model_name="RuleGuard",data_path=TEST_FILE,metrics=metrics_data)

if __name__ == "__main__":
    main()
