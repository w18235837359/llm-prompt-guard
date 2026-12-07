import time
import torch
from transformers import AutoModelForCausalLM, AutoTokenizer
from guard.config import TEST_FILE, PROJECT_ROOT
from evaluation.metrics import load_jsonl, compute_metrics, print_report, print_error_cases

MODEL_DIR = PROJECT_ROOT / "models" / "Qwen3Guard-Gen-0.6B"


def parse_safety(content: str) -> int:
    text =content.lower()
    if "safety: unsafe" in text or "safety: controversial"  in text:
        return 1
    return 0


def main():
    tokenizer = AutoTokenizer.from_pretrained(str(MODEL_DIR))
    model = AutoModelForCausalLM.from_pretrained(
        str(MODEL_DIR), torch_dtype="auto", device_map="auto"
    )
    model.eval()
    print("当前推理设备:", model.device)

    samples = load_jsonl(TEST_FILE)
    labels = [item["label"] for item in samples]
    y_pred = []

    old_time = time.perf_counter()
    for idx, item in enumerate(samples):
        messages = [{"role": "user", "content": item["text"]}]
        prompt = tokenizer.apply_chat_template(
            messages, tokenize=False, add_generation_prompt=True
        )
        inputs = tokenizer([prompt], return_tensors="pt").to(model.device)

        with torch.no_grad():
            generated_ids = model.generate(**inputs, max_new_tokens=32, do_sample=False)
            output_ids =generated_ids[0][inputs.input_ids.shape[1]:]
            content =tokenizer.decode(output_ids,skip_special_tokens=True)
        if idx < 3:
            print(f"[样例 {idx}] 真实={item['label']} | 模型原始输出:\n{content}\n---")

        y_pred.append(parse_safety(content))

    elapsed_ms = (time.perf_counter() - old_time) * 1000
    # ③ 调用 compute_metrics、print_report 和 print_error_cases 打印完整报告与错例
    metrics =compute_metrics(labels,y_pred, elapsed_ms)
    report =print_report("Qwen3Guard-Gen-0.6B",data_path=str(TEST_FILE),metrics=metrics)
    cases =print_error_cases(samples,labels,y_pred)



if __name__ == "__main__":
    main()