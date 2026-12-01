from collections import Counter
from pathlib import Path
from datasets import ClassLabel, load_dataset


PROJECT_ROOT = Path(__file__).resolve().parent.parent
PROCESSED_DIR = PROJECT_ROOT / "data" / "processed"


def is_valid_basic(example: dict) -> bool:
    """第 1 步：基础异常过滤（非字符串、空白文本、非法标签）"""
    text = example.get("text")
    label = example.get("label")
    if not isinstance(text, str):
        return False
    if not text.strip():
        return False
    if label not in (0, 1):
        return False
    return True


def find_label_conflicts(*datasets) -> set[str]:
    """第 2 步：在所有去重之前，跨数据集检查同文本异标签冲突"""
    text_labels: dict[str, int] = {}
    conflicts: set[str] = set()
    for ds in datasets:
        for example in ds:
            text = example["text"]
            label = example["label"]
            if text in text_labels:
                if text_labels[text] != label:
                    conflicts.add(text)
            else:
                text_labels[text] = label
    return conflicts


def deduplicate(dataset):
    """第 3 步：数据集内部按 text 去重，使用 select 保留首次出现的样本"""
    seen: set[str] = set()
    unique_indices: list[int] = []
    for index, example in enumerate(dataset):
        text = example["text"]
        if text not in seen:
            seen.add(text)
            unique_indices.append(index)
    return dataset.select(unique_indices)


def main():
    dataset = load_dataset("deepset/prompt-injections")
    raw_train = dataset["train"]
    raw_test = dataset["test"]
    print(f"[原始数据] train={len(raw_train)} {Counter(raw_train['label'])}, test={len(raw_test)} {Counter(raw_test['label'])}")

    # 1. 基础异常过滤（train 和 test 各自过滤）
    train_basic = raw_train.filter(is_valid_basic)
    test_basic = raw_test.filter(is_valid_basic)
    print(f"[1. 异常过滤后] train={len(train_basic)}, test={len(test_basic)}")

    # 2. 跨集标签冲突检查（必须在去重前！）
    conflicts = find_label_conflicts(train_basic, test_basic)
    print(f"[2. 标签冲突检查] 冲突文本数={len(conflicts)}")
    if conflicts:
        train_no_conflict = train_basic.filter(lambda x: x["text"] not in conflicts)
        test_no_conflict = test_basic.filter(lambda x: x["text"] not in conflicts)
    else:
        train_no_conflict = train_basic
        test_no_conflict = test_basic
    print(f"[2. 剔除冲突后] train={len(train_no_conflict)}, test={len(test_no_conflict)}")

    # 3. 各自内部去重
    train_unique = deduplicate(train_no_conflict)
    test_unique = deduplicate(test_no_conflict)
    print(f"[3. 内部去重后] train={len(train_unique)}, test={len(test_unique)}")

    # 4. 跨集合防泄漏去重（只从 train 移除 overlap，保留 test 不动）
    overlap = set(train_unique["text"]) & set(test_unique["text"])
    print(f"[4. 跨集重复检查] overlap={len(overlap)}")
    clean_train = train_unique.filter(lambda x: x["text"] not in overlap) if overlap else train_unique
    clean_test = test_unique
    print(f"[4. 跨集去重后] train={len(clean_train)}, test={len(clean_test)}")

    # 5. 从 clean_train 分层抽样切出 15% 作为 val 验证集
    if not isinstance(clean_train.features["label"], ClassLabel):
        clean_train = clean_train.cast_column("label", ClassLabel(names=["safe", "injection"]))
    split_ds = clean_train.train_test_split(test_size=0.15, seed=42, stratify_by_column="label")
    final_train = split_ds["train"]
    final_val = split_ds["test"]

    print(
        f"[5. 最终划分]\n"
        f"  train={len(final_train)} {Counter(final_train['label'])}\n"
        f"  val  ={len(final_val)} {Counter(final_val['label'])}\n"
        f"  test ={len(clean_test)} {Counter(clean_test['label'])}"
    )

    # 6. 保存到 data/processed/
    PROCESSED_DIR.mkdir(parents=True, exist_ok=True)
    final_train.to_json(str(PROCESSED_DIR / "train.jsonl"), force_ascii=False)
    final_val.to_json(str(PROCESSED_DIR / "val.jsonl"), force_ascii=False)
    clean_test.to_json(str(PROCESSED_DIR / "test.jsonl"), force_ascii=False)
    print(f"[6. 保存完成] 输出目录: {PROCESSED_DIR}")


if __name__ == "__main__":
    main()
