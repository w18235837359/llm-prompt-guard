import numpy as np
from guard.config import (MODEL_DIR,OUTPUT_DIR,BASE_MODEL,TRAIN_FILE,VAL_FILE)
from transformers import AutoModelForSequenceClassification,AutoTokenizer,Trainer,DataCollatorWithPadding,TrainingArguments
from sklearn.metrics import accuracy_score,f1_score,recall_score
from datasets import load_dataset
def main():
    train_data =load_dataset('json',data_files=str(TRAIN_FILE),split='train')
    eval_data =load_dataset('json',data_files=str(VAL_FILE),split='train')
    tokenizer =AutoTokenizer.from_pretrained(str(BASE_MODEL))
    model =AutoModelForSequenceClassification.from_pretrained(str(BASE_MODEL),num_labels=2)

    def token(dataset):
        data_tokenizer =tokenizer(
            list(dataset['text']),
            truncation=True,
            max_length=512,
            return_attention_mask=True
        )
        return data_tokenizer
    train_data =train_data.map(token,batched=True)
    eval_data =eval_data.map(token,batched=True)
    print('训练集分词完毕,样本条数:',len(train_data))
    print('验证集分词完毕,样本条数:',len(eval_data))

    def compute_metrics(eval_pred):
        logits,labels =eval_pred
        preds=np.argmax(logits,axis=1)
        acc =accuracy_score(labels,preds)
        f1 =f1_score(labels,preds,zero_division=0)
        recall =recall_score(labels,preds,zero_division=0)
        return {
            "acc":acc,
            "f1":f1,
            "recall":recall
        }
    data_collator =DataCollatorWithPadding(
        tokenizer=tokenizer
    )
    train_arguments =TrainingArguments(
        learning_rate=2e-5,
        save_total_limit=2,
        num_train_epochs=3,
        logging_steps=10,
        load_best_model_at_end=True,
        metric_for_best_model='f1',
        save_strategy='epoch',
        eval_strategy='epoch',
        per_device_train_batch_size=16,
        per_device_eval_batch_size=16,
        output_dir=str(OUTPUT_DIR)
    )
    trainer =Trainer(
        model=model,
        args=train_arguments,
        data_collator=data_collator,
        train_dataset=train_data,
        eval_dataset=eval_data,
        compute_metrics=compute_metrics,
        #保存分词器
        processing_class=tokenizer
    )
    trainer.train()
    trainer.save_model(str(MODEL_DIR))
    print('微调训练保存完成✅️')
if __name__ == "__main__":
    main()