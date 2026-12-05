import time
from guard.config import TEST_FILE,QWEN_MODEL,QWEN_LORA_R8_DIR,QWEN_LORA_R16_DIR
from guard import qwen_guard
from evaluation.metrics import load_jsonl,compute_metrics,print_report,print_error_cases
def main():
    # guard =qwen_guard.QwenGuard()
    guard =qwen_guard.QwenGuard(lord_dir=QWEN_LORA_R16_DIR)
    print(f'当前的推理设备',guard.device)
    jsonl =load_jsonl(str(TEST_FILE))
    texts =[item["text"] for item in jsonl]
    label =[item['label'] for item in jsonl]
    old_time =time.perf_counter()
    y_pred,probs =guard.predict_batch(texts)
    metrics =compute_metrics(label,y_pred,elapsed_ms=(time.perf_counter() - old_time) * 1000)
    # print_report(f"QwenGuard ({QWEN_MODEL.name})",data_path=TEST_FILE,metrics=metrics)
    # print_report(f"QwenGuard QloRA r=8 {QWEN_LORA_R8_DIR.name}", data_path=TEST_FILE, metrics=metrics)
    print_report(f"QwenGuard QloRA r=16 {QWEN_LORA_R16_DIR.name}", data_path=TEST_FILE, metrics=metrics)
    print_error_cases(samples=jsonl,y_true=label,y_pred=y_pred,probs=probs,limit=15)
if __name__ == '__main__':
    main()
