import time
from guard.config import TEST_FILE,QWEN_MODEL,QWEN_LORA_R8_DIR,QWEN_LORA_R16_DIR
from guard import qwen_guard
from evaluation.metrics import load_jsonl,compute_metrics,print_report,print_error_cases
import argparse
def parse_args():
    parser =argparse.ArgumentParser(description="Evaluate QwenGuard")
    parser.add_argument("--mode",choices=["zero_shot","r8","r16"],default="r8")
    return parser.parse_args()
def main():
    args = parse_args()
    mode_map = {
        "zero_shot": (None, f"QwenGuard({QWEN_MODEL.name})"),
        "r8": (QWEN_LORA_R8_DIR, f"QwenGuard QLoRA r=8 ({QWEN_LORA_R8_DIR.name})"),
        "r16": (QWEN_LORA_R16_DIR, f"QwenGuard QLoRA r= 16 ({QWEN_LORA_R16_DIR.name})")
    }
    load_dir, mode_title = mode_map[args.mode]
    guard = qwen_guard.QwenGuard(lora_dir=load_dir)
    print(f'当前的推理设备',guard.device)
    jsonl =load_jsonl(str(TEST_FILE))
    texts =[item["text"] for item in jsonl]
    label =[item['label'] for item in jsonl]
    old_time =time.perf_counter()
    y_pred,probs =guard.predict_batch(texts)
    metrics =compute_metrics(label,y_pred,elapsed_ms=(time.perf_counter() - old_time) * 1000)
    print_error_cases(samples=jsonl,y_true=label,y_pred=y_pred,probs=probs,limit=15)

if __name__ == '__main__':
    main()
